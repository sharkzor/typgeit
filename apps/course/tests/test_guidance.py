import uuid

from django.db import connection
from django.db.migrations.executor import MigrationExecutor
from django.test import Client, SimpleTestCase, TestCase, TransactionTestCase
from django.urls import reverse

from apps.course import guidance
from apps.course.models import Attempt, RouteAdvance
from apps.course.ratings import stars_for_accuracy
from apps.course.route import FINAL_TEXTS, ROUTE_SLUGS, STEPS, tempo_goal
from apps.course.views import _best_stars, _step_states

from .test_app import PASSWORD, make_user, post_result

FIRST, SECOND, THIRD = ROUTE_SLUGS[:3]
TEXT = {s.slug: s.text for s in STEPS}
FINAL = FINAL_TEXTS[0]


def step_payload(slug, errors, **extra):
    return {"active_ms": 8000, "correct": len(TEXT[slug]), "errors": errors, **extra}


def final_payload(correct_errors=0, active_ms=30000, **extra):
    return {"active_ms": active_ms, "correct": len(FINAL.text), "errors": correct_errors, **extra}


class GoalRuleTests(SimpleTestCase):
    def test_goal_uses_unrounded_accuracy(self):
        self.assertTrue(guidance.goal_met(180, 20))
        self.assertFalse(guidance.goal_met(179, 21))
        # 89,5% rondt voor de sterren naar 90, maar haalt het doel niet.
        self.assertFalse(guidance.meets_percent(179, 21, 90))
        self.assertFalse(guidance.meets_percent(895, 105, 90))
        self.assertTrue(guidance.meets_percent(900, 100, 90))

    def test_step_state_transitions(self):
        low, good = (1, 20, 20), (1, 40, 0)
        state = guidance.step_state
        self.assertEqual(state([])["state"], "none")
        self.assertEqual(state([low])["state"], "retry")
        self.assertFalse(state([low])["forward"])
        self.assertEqual(state([low, low])["state"], "choice")
        self.assertFalse(state([low, low])["forward"])
        self.assertEqual(state([low, low], advanced=True)["state"], "advanced")
        self.assertTrue(state([low, low], advanced=True)["forward"])
        self.assertEqual(state([low, low, good], advanced=True)["state"], "met")
        # Na behaald of bewust verder vangt een latere lage poging niemand meer.
        self.assertEqual(state([good, low])["state"], "met")
        self.assertEqual(state([(0, 1, 50)])["state"], "legacy")
        self.assertEqual(state([(0, 1, 50), low])["state"], "legacy")

    def test_tempo_rules(self):
        self.assertEqual(guidance.standard_wpm(300, 60000), 60)
        self.assertEqual(guidance.tempo_reason(180, 20, 200, 30000), None)
        self.assertEqual(guidance.tempo_reason(179, 21, 200, 30000), "accuracy")
        self.assertEqual(guidance.tempo_reason(140, 0, 149, 30000), "short")
        self.assertEqual(guidance.tempo_reason(300, 0, 300, 19999), "time")
        outcome = guidance.tempo_outcome(300, 0, 300, 30000, None)
        self.assertTrue(outcome["qualifies"])
        self.assertIsNone(outcome["met"])
        better = guidance.tempo_outcome(300, 0, 300, 30000, 119)
        self.assertEqual((better["wpm"], better["target_wpm"], better["met"]), (120, 120, True))
        self.assertFalse(guidance.tempo_outcome(300, 0, 300, 31000, 119)["met"])


class GuidedFlowTests(TestCase):
    def setUp(self):
        self.user = make_user("kind@example.com")
        self.client.force_login(self.user)

    def save(self, slug, errors, **extra):
        return post_result(self.client, step_payload(slug, errors, **extra), slug)

    def low(self, slug):
        return self.save(slug, len(TEXT[slug]))

    def test_retry_requires_one_full_attempt_then_explicit_choice(self):
        first = self.low(FIRST)
        self.assertEqual(first.status_code, 201)
        body = first.json()
        self.assertFalse(body["goal_met"])
        self.assertEqual(body["guidance"]["state"], "retry")
        self.assertFalse(body["guidance"]["forward"])
        second = self.low(FIRST).json()
        self.assertEqual(second["guidance"]["state"], "choice")
        self.assertFalse(second["guidance"]["forward"])
        advance = self.client.post(reverse("advance_step", args=[FIRST]))
        self.assertEqual(advance.status_code, 200)
        self.assertEqual(advance.json()["guidance"]["state"], "advanced")
        self.assertTrue(advance.json()["guidance"]["forward"])
        self.assertEqual(self.client.get(reverse("exercise", args=[SECOND])).status_code, 200)
        # Later vrijwillig herhalen met een lage score zet het kind niet opnieuw vast.
        again = self.low(FIRST).json()
        self.assertEqual(again["guidance"]["state"], "advanced")

    def test_advance_refused_before_second_attempt_and_for_unknown(self):
        self.low(FIRST)
        refused = self.client.post(reverse("advance_step", args=[FIRST]))
        self.assertEqual(refused.status_code, 409)
        self.assertFalse(RouteAdvance.objects.exists())
        self.assertEqual(
            self.client.post(reverse("advance_step", args=["lang-1"])).status_code, 404
        )

    def test_override_is_not_goal_met_and_a_later_success_updates(self):
        self.low(FIRST)
        self.low(FIRST)
        self.client.post(reverse("advance_step", args=[FIRST]))
        home = self.client.get(reverse("home"))
        self.assertContains(home, "nog oefenen")
        self.assertNotContains(home, "doel gehaald</span>")
        good = self.save(FIRST, 0).json()
        self.assertEqual(good["guidance"]["state"], "met")
        self.assertContains(self.client.get(reverse("home")), "doel gehaald</span>")

    def test_direct_urls_to_later_steps_redirect_while_retry_pending(self):
        self.low(FIRST)
        for slug in (SECOND, THIRD):
            response = self.client.get(reverse("exercise", args=[slug]))
            self.assertRedirects(
                response, reverse("exercise", args=[FIRST]), fetch_redirect_response=False
            )
        # Open blijven: dezelfde stap, vrij herhalen, eindteksten en overzichtspagina's.
        for url in (
            reverse("exercise", args=[FIRST]),
            reverse("exercise", args=["herhaal-1-1"]),
            reverse("exercise", args=[FINAL.slug]),
            reverse("home"),
            reverse("practice"),
            reverse("progress"),
        ):
            self.assertEqual(self.client.get(url).status_code, 200, url)
        self.assertEqual(Client().get(reverse("exercise", args=[SECOND])).status_code, 200)
        self.save(FIRST, 0)
        self.assertEqual(self.client.get(reverse("exercise", args=[SECOND])).status_code, 200)

    def test_no_global_prerequisite_lock_for_unvisited_steps(self):
        self.assertEqual(
            self.client.get(reverse("exercise", args=[ROUTE_SLUGS[-2]])).status_code, 200
        )

    def test_gate_only_blocks_the_failing_users_account(self):
        self.low(FIRST)
        other = Client()
        other.force_login(make_user("ander@example.com"))
        self.assertEqual(other.get(reverse("exercise", args=[SECOND])).status_code, 200)

    def test_boundary_attempt_is_low_but_keeps_rounded_stars(self):
        length = len(TEXT[FIRST])
        errors = max(1, round(length * 0.1))
        correct = length
        while guidance.goal_met(correct, errors):
            errors += 1
        attempt = Attempt.objects.create(
            user=self.user,
            exercise_slug=FIRST,
            active_ms=5000,
            correct_keystrokes=correct,
            error_keystrokes=errors,
            target_length=length,
            goal_version=1,
        )
        self.assertFalse(attempt.goal_met)

    def test_progress_and_home_show_needs_practice_links(self):
        self.low(FIRST)
        home = self.client.get(reverse("home"))
        self.assertContains(home, "Nog oefenen (1)")
        progress = self.client.get(reverse("progress"))
        self.assertContains(progress, "Nog oefenen")
        self.assertContains(progress, "doel nog niet gehaald")
        self.assertContains(progress, reverse("exercise", args=[FIRST]))


class LastStepAndGuestTests(TestCase):
    LAST = STEPS[-1]

    def finish_route_except_last(self, user):
        Attempt.objects.bulk_create(
            Attempt(
                user=user,
                exercise_slug=step.slug,
                active_ms=5000,
                correct_keystrokes=len(step.text),
                error_keystrokes=0,
                target_length=len(step.text),
                goal_version=1,
            )
            for step in STEPS[:-1]
        )

    def test_last_strict_step_never_offers_a_choice_and_ends_at_home_when_met(self):
        user = make_user("kind@example.com")
        self.client.force_login(user)
        self.finish_route_except_last(user)
        slug = self.LAST.slug
        self.assertIsNotNone(tempo_goal(self.LAST))

        def low():
            payload = step_payload(slug, len(TEXT[slug]))
            return post_result(self.client, payload, slug).json()

        for _ in range(3):
            self.assertEqual(low()["guidance"]["state"], "retry")
        self.assertNotIn("Oefenroute geoefend!", self.client.get(reverse("home")).content.decode())
        page = self.client.get(reverse("exercise", args=[slug]))
        self.assertEqual(page.context["guided_config"]["continueUrl"], reverse("home"))
        self.assertEqual(self.client.post(reverse("advance_step", args=[slug])).status_code, 409)
        good = post_result(self.client, step_payload(slug, 0, active_ms=1000), slug).json()
        self.assertEqual(good["guidance"]["state"], "met")
        self.assertIn("Oefenroute geoefend!", self.client.get(reverse("home")).content.decode())

    def test_guest_page_lists_earlier_steps_for_client_side_tip_only(self):
        guest = Client()
        config = guest.get(reverse("exercise", args=[THIRD])).context["guided_config"]
        self.assertEqual([s["slug"] for s in config["earlierSteps"]], [FIRST, SECOND])
        self.assertEqual(guest.get(reverse("exercise", args=[THIRD])).status_code, 200)
        self.client.force_login(make_user("kind@example.com"))
        account = self.client.get(reverse("exercise", args=[THIRD])).context["guided_config"]
        self.assertEqual(account["earlierSteps"], [])


class StrictTempoTests(TestCase):
    """Stappen zonder nieuwe toetsen (SECOND, module 1: 5 WPM) eisen nauwkeurigheid én tempo."""

    def setUp(self):
        self.user = make_user("kind@example.com")
        self.client.force_login(self.user)
        self.text = TEXT[SECOND]

    def save(self, correct, errors, active_ms, user_client=None):
        payload = {"active_ms": active_ms, "correct": correct, "errors": errors}
        return post_result(user_client or self.client, payload, SECOND).json()

    def test_goal_boundaries_are_unrounded(self):
        self.assertTrue(guidance.tempo_met(5, 12000, 5))
        self.assertFalse(guidance.tempo_met(5, 12001, 5))
        # 4,99 woorden per minuut rondt af naar 5 maar haalt het doel niet.
        self.assertFalse(guidance.tempo_met(499, 1200000, 5))
        self.assertTrue(guidance.attempt_goal(90, 10, 1, 5)["accuracy_met"])
        self.assertFalse(guidance.attempt_goal(899, 101, 1, 5)["accuracy_met"])

    def test_both_goals_in_same_attempt_are_required(self):
        n = len(self.text)
        slow = self.save(n, 0, n * 12000)
        self.assertEqual(slow["guidance"]["state"], "retry")
        self.assertFalse(slow["goal_met"])
        self.assertTrue(slow["goal"]["accuracy_met"])
        self.assertFalse(slow["goal"]["speed_met"])
        sloppy = self.save(n, n, 100)
        self.assertTrue(sloppy["goal"]["speed_met"])
        self.assertFalse(sloppy["goal"]["accuracy_met"])
        self.assertEqual(sloppy["guidance"]["state"], "retry")

    def test_no_choice_or_advance_after_repeated_misses(self):
        for _ in range(3):
            body = self.save(len(self.text), 0, len(self.text) * 12000)
            self.assertEqual(body["guidance"]["state"], "retry")
            self.assertFalse(body["guidance"]["forward"])
        self.assertEqual(self.client.post(reverse("advance_step", args=[SECOND])).status_code, 409)
        self.assertFalse(RouteAdvance.objects.exists())

    def test_pending_step_blocks_direct_later_url_but_not_practice(self):
        self.client.post(reverse("advance_step", args=[FIRST]))
        self.save(len(self.text), 0, len(self.text) * 12000)
        self.assertRedirects(
            self.client.get(reverse("exercise", args=[THIRD])),
            reverse("exercise", args=[SECOND]),
        )
        self.assertEqual(self.client.get(reverse("practice")).status_code, 200)

    def test_met_releases_and_later_low_does_not_retrap(self):
        n = len(self.text)
        self.assertEqual(self.save(n, 0, 1000)["guidance"]["state"], "met")
        self.assertEqual(self.save(n, n, n * 12000)["guidance"]["state"], "met")

    def test_old_policy_access_is_preserved(self):
        n = len(self.text)
        Attempt.objects.create(
            user=self.user,
            exercise_slug=SECOND,
            active_ms=n * 12000,
            correct_keystrokes=n,
            error_keystrokes=0,
            target_length=n,
            goal_version=1,
        )
        Attempt.objects.create(
            user=self.user,
            exercise_slug=THIRD,
            active_ms=1,
            correct_keystrokes=0,
            error_keystrokes=5,
            target_length=5,
            goal_version=0,
        )
        states = _step_states(self.user)
        self.assertEqual(states[SECOND]["state"], "legacy")
        self.assertEqual(states[THIRD]["state"], "legacy")

    def test_old_v1_lows_are_still_pending(self):
        for _ in range(3):
            Attempt.objects.create(
                user=self.user,
                exercise_slug=SECOND,
                active_ms=1000,
                correct_keystrokes=0,
                error_keystrokes=5,
                target_length=5,
                goal_version=1,
            )
        self.assertEqual(_step_states(self.user)[SECOND]["state"], "retry")

    def test_accounts_do_not_share_progress(self):
        other = make_user("ander@example.com")
        n = len(self.text)
        self.save(n, 0, 1000)
        self.assertNotIn(SECOND, _step_states(other))
        self.assertEqual(_best_stars(other), {})


class BestStarsTests(TestCase):
    def setUp(self):
        self.user = make_user("kind@example.com")
        self.client.force_login(self.user)

    def attempt(self, slug, correct, errors):
        Attempt.objects.create(
            user=self.user,
            exercise_slug=slug,
            active_ms=1000,
            correct_keystrokes=correct,
            error_keystrokes=errors,
            target_length=correct,
            goal_version=2,
        )

    def test_best_is_the_best_real_attempt_and_never_lowered(self):
        self.attempt(SECOND, 100, 0)
        self.attempt(SECOND, 50, 50)
        self.assertEqual(_best_stars(self.user)[SECOND], 5)
        self.attempt(THIRD, 10, 10)
        self.assertEqual(_best_stars(self.user)[THIRD], stars_for_accuracy(50))

    def test_home_and_practice_show_best_and_unattempted_labels(self):
        self.attempt(SECOND, 100, 0)
        home = self.client.get(reverse("home")).content.decode()
        self.assertIn("Beste: 5 van 5 sterren", home)
        self.assertIn("Nog niet geoefend", home)
        self.assertIn("Nog niet geoefend", self.client.get(reverse("practice")).content.decode())

    def test_guest_pages_load_template_not_server_stars(self):
        guest = Client()
        home = guest.get(reverse("home")).content.decode()
        self.assertIn('id="best-template"', home)
        self.assertNotIn("Beste:", home)


class IdempotentSaveTests(TestCase):
    def setUp(self):
        self.user = make_user("kind@example.com")
        self.client.force_login(self.user)

    def test_same_attempt_id_is_stored_once_and_returns_same_state(self):
        attempt_id = str(uuid.uuid4())
        payload = step_payload(FIRST, len(TEXT[FIRST]), attempt_id=attempt_id)
        first = post_result(self.client, payload, FIRST)
        second = post_result(self.client, payload, FIRST)
        self.assertEqual((first.status_code, second.status_code), (201, 200))
        self.assertTrue(second.json()["duplicate"])
        self.assertEqual(first.json()["guidance"], second.json()["guidance"])
        self.assertEqual(Attempt.objects.count(), 1)

    def test_new_attempt_id_is_a_new_attempt(self):
        for _ in range(2):
            post_result(self.client, step_payload(FIRST, len(TEXT[FIRST])), FIRST)
        self.assertEqual(Attempt.objects.count(), 2)

    def test_reused_id_with_other_data_conflicts(self):
        attempt_id = str(uuid.uuid4())
        post_result(self.client, step_payload(FIRST, 0, attempt_id=attempt_id), FIRST)
        changed = post_result(self.client, step_payload(FIRST, 3, attempt_id=attempt_id), FIRST)
        other_slug = post_result(
            self.client, step_payload(SECOND, 0, attempt_id=attempt_id), SECOND
        )
        self.assertEqual((changed.status_code, other_slug.status_code), (409, 409))
        self.assertEqual(Attempt.objects.count(), 1)

    def test_invalid_ids_are_rejected(self):
        for bad in ("nope", 5, None, str(uuid.uuid4()).upper()):
            payload = step_payload(FIRST, 0, attempt_id=bad)
            self.assertEqual(post_result(self.client, payload, FIRST).status_code, 400, bad)
        self.assertEqual(Attempt.objects.count(), 0)

    def test_other_users_may_not_collide_on_ids(self):
        attempt_id = str(uuid.uuid4())
        post_result(self.client, step_payload(FIRST, 0, attempt_id=attempt_id), FIRST)
        other = Client()
        other.force_login(make_user("ander@example.com"))
        response = post_result(other, step_payload(FIRST, 0, attempt_id=attempt_id), FIRST)
        self.assertEqual(response.status_code, 201)

    def test_csrf_is_enforced_and_unverified_users_cannot_advance(self):
        strict = Client(enforce_csrf_checks=True)
        strict.login(username="kind", password=PASSWORD)
        url = reverse("save_result", args=[FIRST])
        body = step_payload(FIRST, 0, attempt_id=str(uuid.uuid4()))
        self.assertEqual(
            strict.post(url, data=body, content_type="application/json").status_code, 403
        )
        self.assertEqual(strict.post(reverse("advance_step", args=[FIRST])).status_code, 403)
        unverified = Client()
        unverified.force_login(make_user("nieuw@example.com", verified=False))
        self.assertEqual(unverified.post(reverse("advance_step", args=[FIRST])).status_code, 403)

    def test_guest_gets_instruction_only_and_no_server_state(self):
        guest = Client()
        response = post_result(guest, step_payload(FIRST, 0), FIRST)
        self.assertEqual(response.status_code, 403)
        page = guest.get(reverse("exercise", args=[FIRST]))
        self.assertContains(page, "guided-config")
        self.assertNotContains(page, "tempo-reference")


class TempoTests(TestCase):
    def setUp(self):
        self.user = make_user("kind@example.com")
        self.client.force_login(self.user)

    reference = (
        None  # wat de pagina als referentie kent, zoals bij het laden of na de laatste opslag
    )

    def save(self, **kwargs):
        kwargs.setdefault("reference_id", self.reference)
        response = post_result(self.client, final_payload(**kwargs), FINAL.slug)
        if response.status_code in (200, 201) and response.json()["tempo_reference"]:
            self.reference = response.json()["tempo_reference"]["id"]
        return response

    def test_first_qualifying_attempt_is_startpoint_then_compares_to_previous(self):
        first = self.save().json()["tempo"]
        self.assertTrue(first["qualifies"])
        self.assertIsNone(first["previous_wpm"])
        self.assertIsNone(first["met"])
        faster = self.save(active_ms=20000).json()["tempo"]
        self.assertEqual(faster["previous_wpm"], first["wpm"])
        self.assertTrue(faster["met"])

    def test_duplicate_does_not_change_reference_and_is_not_compared_to_itself(self):
        attempt_id = str(uuid.uuid4())
        first = self.save(attempt_id=attempt_id)
        again = self.save(attempt_id=attempt_id, reference_id=None)
        self.assertEqual(first.json()["tempo"], again.json()["tempo"])
        self.assertIsNone(again.json()["tempo"]["previous_wpm"])

    def test_reference_is_fixed_before_the_attempt_even_if_another_tab_saves_first(self):
        self.save(active_ms=60000)  # tab A laadt de pagina met dit vorige tempo
        page_a = self.reference
        first_wpm = self.save(active_ms=60000).json()["tempo"]["wpm"]
        self.reference = page_a
        tab_b = self.save(active_ms=22000, reference_id=page_a).json()["tempo"]
        self.assertEqual(tab_b["previous_wpm"], first_wpm)
        late = self.save(active_ms=23000, reference_id=page_a).json()["tempo"]
        self.assertEqual(late["previous_wpm"], first_wpm)
        self.assertEqual(late["target_wpm"], first_wpm + 1)

    def test_duplicate_after_another_saved_attempt_keeps_original_reference(self):
        self.save(active_ms=60000)
        page = self.reference
        attempt_id = str(uuid.uuid4())
        original = self.save(attempt_id=attempt_id, active_ms=40000, reference_id=page).json()
        self.save(active_ms=21000, reference_id=page)
        again = self.save(attempt_id=attempt_id, active_ms=40000, reference_id=page)
        self.assertEqual(again.status_code, 200)
        self.assertEqual(again.json()["tempo"], original["tempo"])
        self.assertNotEqual(again.json()["tempo_reference"]["id"], page)

    def test_reference_must_be_an_own_qualifying_attempt_of_the_same_text(self):
        self.save()
        good = self.reference
        other_user = make_user("ander@example.com")
        stranger = Attempt.objects.create(
            user=other_user,
            exercise_slug=FINAL.slug,
            active_ms=60000,
            correct_keystrokes=len(FINAL.text),
            error_keystrokes=0,
            target_length=len(FINAL.text),
            goal_version=1,
        )
        too_fast = self.save(active_ms=5000).json()
        self.assertFalse(too_fast["tempo"]["qualifies"])
        fast_row = Attempt.objects.filter(exercise_slug=FINAL.slug, active_ms=5000).get()
        for bad in (stranger.id, fast_row.id, 10**9, "7", True):
            response = self.save(reference_id=bad)
            self.assertEqual(response.status_code, 400, bad)
        self.assertEqual(self.save(reference_id=good).status_code, 201)
        step = post_result(self.client, step_payload(FIRST, 0, reference_id=good), FIRST)
        self.assertEqual(step.status_code, 400)

    def test_too_fast_or_inaccurate_attempts_do_not_replace_reference(self):
        reference = self.save().json()["tempo"]["wpm"]
        fast = self.save(active_ms=5000).json()["tempo"]
        sloppy = self.save(correct_errors=len(FINAL.text)).json()["tempo"]
        self.assertEqual((fast["qualifies"], fast["reason"]), (False, "time"))
        self.assertEqual((sloppy["qualifies"], sloppy["reason"]), (False, "accuracy"))
        after = self.save().json()["tempo"]
        self.assertEqual(after["previous_wpm"], reference)

    def test_steps_have_no_tempo_and_stars_unchanged(self):
        response = post_result(self.client, step_payload(FIRST, 0), FIRST)
        self.assertIsNone(response.json()["tempo"])
        self.save(active_ms=30000)
        self.assertEqual(Attempt.objects.filter(exercise_slug=FINAL.slug).first().stars, 5)


class OldDataMigrationTests(TransactionTestCase):
    def test_old_attempts_stay_legacy_and_unlocked(self):
        executor = MigrationExecutor(connection)
        executor.migrate([("course", "0001_initial")])
        old_apps = executor.loader.project_state([("course", "0001_initial")]).apps
        user_model = old_apps.get_model("auth", "User")
        old_attempt = old_apps.get_model("course", "Attempt")
        user = user_model.objects.create(username="oud")
        old_attempt.objects.create(
            user=user,
            exercise_slug=FIRST,
            active_ms=1000,
            correct_keystrokes=1,
            error_keystrokes=60,
            target_length=61,
        )
        executor = MigrationExecutor(connection)
        executor.migrate(executor.loader.graph.leaf_nodes())
        migrated = Attempt.objects.get()
        self.assertEqual((migrated.goal_version, migrated.attempt_id), (0, None))
        self.assertIsNone(migrated.goal_met)
        client = Client()
        client.force_login(migrated.user)
        self.assertEqual(client.get(reverse("exercise", args=[SECOND])).status_code, 200)
        self.assertEqual(client.get(reverse("progress")).status_code, 200)
