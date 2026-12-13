import json
import uuid

from django.db import connection
from django.db.migrations.executor import MigrationExecutor
from django.test import SimpleTestCase, TestCase, TransactionTestCase
from django.urls import reverse

from apps.course import exam as exams
from apps.course import guidance
from apps.course.exercises import EXERCISES
from apps.course.models import Attempt, RouteAdvance
from apps.course.route import (
    ALL_ROUTE_KEYS,
    EXAM,
    EXAM_BY_SLUG,
    PRACTICE,
    PRACTICE_BY_SLUG,
    STEPS,
    lookup,
    route_progress,
)

from .test_app import make_user

FIRST = EXAM[0]
LENGTH = len(FIRST.text)
MAX_ERRORS = LENGTH // 9  # 100 * L >= 90 * (L + e)
MAX_MS = LENGTH * 600  # L * 12000 >= 20 * ms


def complete_route(user, legacy=False):
    """Alle routestappen vrijgegeven. Met legacy: de helft oud, één stap met 'toch verder'."""
    rows = []
    for index, step in enumerate(STEPS):
        old = legacy and index % 2 == 0
        rows.append(
            Attempt(
                user=user,
                exercise_slug=step.slug,
                active_ms=1000,
                correct_keystrokes=len(step.text),
                error_keystrokes=0,
                target_length=len(step.text),
                goal_version=0 if old else guidance.GOAL_VERSION,
            )
        )
    Attempt.objects.bulk_create(rows)
    if legacy:
        # Een stap met twee lage pogingen en de bewuste keuze 'toch verder'.
        step = STEPS[1]
        Attempt.objects.filter(user=user, exercise_slug=step.slug).delete()
        for _ in range(2):
            Attempt.objects.create(
                user=user,
                exercise_slug=step.slug,
                active_ms=1000,
                correct_keystrokes=len(step.text),
                error_keystrokes=len(step.text),
                target_length=len(step.text),
                goal_version=guidance.GOAL_VERSION,
            )
        RouteAdvance.objects.create(user=user, exercise_slug=step.slug)


def exam_payload(exam=FIRST, errors=0, active_ms=MAX_MS, paused=False, **extra):
    return {
        "active_ms": active_ms,
        "correct": len(exam.text),
        "errors": errors,
        "attempt_id": str(uuid.uuid4()),
        "paused": paused,
        **extra,
    }


def post_exam(client, payload, slug=FIRST.slug):
    body = payload if isinstance(payload, str | bytes) else json.dumps(payload)
    return client.post(
        reverse("save_result", args=[slug]), data=body, content_type="application/json"
    )


class ExamContentTests(SimpleTestCase):
    def test_six_new_texts_with_exam_slugs(self):
        self.assertEqual([e.slug for e in EXAM], [f"eind-{n}" for n in range(1, 7)])
        self.assertEqual(len({e.text for e in EXAM}), 6)
        self.assertFalse(set(EXAM_BY_SLUG) & set(PRACTICE_BY_SLUG))
        self.assertIs(lookup("eind-3"), EXAM[2])

    def test_length_between_250_and_350(self):
        for exam in EXAM:
            self.assertTrue(250 <= len(exam.text) <= 350, (exam.slug, len(exam.text)))

    def test_only_taught_characters(self):
        for exam in EXAM:
            self.assertEqual(set(exam.text) - ALL_ROUTE_KEYS, set(), exam.slug)

    def test_no_overlap_with_other_texts(self):
        others = [s.text for s in STEPS] + [p.text for p in PRACTICE] + [e.text for e in EXERCISES]
        for exam in EXAM:
            grams = {exam.text[i : i + 25] for i in range(len(exam.text) - 24)}
            for text in others:
                self.assertFalse(any(g in text for g in grams), exam.slug)
        for first in EXAM:
            for second in EXAM:
                if first is not second:
                    grams = {first.text[i : i + 25] for i in range(len(first.text) - 24)}
                    self.assertFalse(any(g in second.text for g in grams))


class ExamOutcomeTests(SimpleTestCase):
    def outcome(self, errors=0, ms=MAX_MS, paused=False):
        return guidance.exam_outcome(LENGTH, errors, LENGTH, ms, paused)

    def test_exact_boundaries_pass(self):
        outcome = self.outcome(MAX_ERRORS, MAX_MS)
        self.assertTrue(outcome["passed"])
        self.assertGreaterEqual(outcome["wpm"], 20.0)

    def test_just_below_fails(self):
        slow = self.outcome(0, MAX_MS + 1)
        self.assertEqual(
            (slow["accuracy_met"], slow["speed_met"], slow["passed"]), (True, False, False)
        )
        self.assertLess(slow["wpm"], 20.0 + 0.0001)
        sloppy = self.outcome(MAX_ERRORS + 1, MAX_MS)
        self.assertEqual(
            (sloppy["accuracy_met"], sloppy["speed_met"], sloppy["passed"]), (False, True, False)
        )

    def test_pause_never_passes(self):
        self.assertFalse(self.outcome(0, 1000, paused=True)["passed"])


class ExamTestBase(TestCase):
    def setUp(self):
        self.user = make_user("eind@example.com")
        complete_route(self.user)
        self.client.force_login(self.user)

    def pass_exam(self, slug=FIRST.slug, **kwargs):
        exam = EXAM_BY_SLUG[slug]
        return post_exam(self.client, exam_payload(exam, **kwargs), slug)


class ExamGatingTests(TestCase):
    def locked(self, response):
        self.assertEqual(response.status_code, 200)
        self.assertNotContains(response, 'id="exercise"')
        self.assertTemplateUsed(response, "course/exam_locked.html")

    def test_guest(self):
        response = self.client.get(reverse("exam_start"))
        self.locked(response)
        self.assertContains(response, "Alleen met een account")
        self.locked(self.client.get(reverse("exercise", args=[FIRST.slug])))
        self.assertEqual(post_exam(self.client, exam_payload()).status_code, 403)
        self.assertFalse(Attempt.objects.exists())

    def test_unverified(self):
        user = make_user("nietbevestigd@example.com", verified=False)
        complete_route(user)
        self.client.force_login(user)
        self.locked(self.client.get(reverse("exam_start")))
        self.assertContains(self.client.get(reverse("exam_start")), "Bevestig eerst je e-mailadres")
        self.assertEqual(post_exam(self.client, exam_payload()).status_code, 403)

    def test_route_not_done_shows_remaining_and_rejects_save(self):
        user = make_user("bijna@example.com")
        complete_route(user)
        Attempt.objects.filter(user=user, exercise_slug=STEPS[-1].slug).delete()
        Attempt.objects.filter(user=user, exercise_slug=STEPS[-2].slug).delete()
        self.client.force_login(user)
        response = self.client.get(reverse("exam_start"))
        self.locked(response)
        self.assertContains(response, "Nog <strong>2</strong> opdrachten")
        self.locked(self.client.get(reverse("exercise", args=[FIRST.slug])))
        before = Attempt.objects.count()
        response = post_exam(self.client, exam_payload())
        self.assertEqual(response.status_code, 403)
        self.assertEqual(Attempt.objects.count(), before)

    def test_pending_retry_counts_as_remaining(self):
        user = make_user("retry@example.com")
        complete_route(user)
        step = STEPS[-1]
        Attempt.objects.filter(user=user, exercise_slug=step.slug).delete()
        Attempt.objects.create(
            user=user,
            exercise_slug=step.slug,
            active_ms=1000,
            correct_keystrokes=1,
            error_keystrokes=len(step.text),
            target_length=len(step.text),
            goal_version=guidance.GOAL_VERSION,
        )
        self.client.force_login(user)
        self.assertContains(
            self.client.get(reverse("exam_start")), "Nog <strong>1</strong> opdracht "
        )

    def test_mixed_legacy_and_advanced_route_unlocks(self):
        user = make_user("gemengd@example.com")
        complete_route(user, legacy=True)
        self.assertTrue(route_progress(*self._states(user))["all_done"])
        self.client.force_login(user)
        response = self.client.get(reverse("exam_start"))
        self.assertContains(response, 'data-slug="eind-')
        exam = response.context["exercise"]
        self.assertEqual(
            post_exam(self.client, exam_payload(exam), exam.slug).status_code,
            201,
        )

    def _states(self, user):
        from apps.course.views import _step_states

        states = _step_states(user)
        return set(states), states

    def test_unknown_exam_is_404(self):
        user = make_user("x@example.com")
        self.client.force_login(user)
        self.assertEqual(self.client.get("/oefening/eind-9/").status_code, 404)


class ExamSaveTests(ExamTestBase):
    def test_pass_response_and_stored_pause_flag(self):
        response = self.pass_exam(errors=MAX_ERRORS)
        self.assertEqual(response.status_code, 201)
        exam = response.json()["exam"]
        self.assertTrue(exam["passed"] and exam["accuracy_met"] and exam["speed_met"])
        self.assertTrue(exam["diploma_earned"] and exam["first_pass"])
        self.assertEqual(exam["diploma_url"], reverse("diploma"))
        self.assertFalse(Attempt.objects.get(exercise_slug=FIRST.slug).paused)

    def test_just_below_does_not_pass(self):
        slow = self.pass_exam(active_ms=MAX_MS + 1).json()["exam"]
        sloppy = self.pass_exam(errors=MAX_ERRORS + 1).json()["exam"]
        self.assertEqual(
            (slow["speed_met"], slow["accuracy_met"], slow["passed"]), (False, True, False)
        )
        self.assertEqual(
            (sloppy["speed_met"], sloppy["accuracy_met"], sloppy["passed"]), (True, False, False)
        )
        self.assertFalse(sloppy["diploma_earned"])
        self.assertIsNone(exams.diploma(self.user))

    def test_paused_never_passes(self):
        exam = self.pass_exam(paused=True, active_ms=1000).json()["exam"]
        self.assertEqual(
            (exam["paused"], exam["passed"], exam["diploma_earned"]), (True, False, False)
        )
        self.assertTrue(Attempt.objects.get(exercise_slug=FIRST.slug).paused)
        self.assertIsNone(exams.diploma(self.user))

    def test_paused_field_is_strict_and_exam_only(self):
        for bad in ("true", 1, None):
            self.assertEqual(self.pass_exam(paused=bad).status_code, 400, bad)
        payload = exam_payload()
        del payload["paused"]
        self.assertEqual(post_exam(self.client, payload).status_code, 400)
        self.assertEqual(post_exam(self.client, exam_payload(reference_id=None)).status_code, 400)
        plain = {"active_ms": 5000, "correct": 4, "errors": 0, "attempt_id": str(uuid.uuid4())}
        step = STEPS[0]
        plain["correct"] = len(step.text)
        self.assertEqual(
            post_exam(self.client, {**plain, "paused": False}, step.slug).status_code, 400
        )
        self.assertEqual(post_exam(self.client, plain, step.slug).status_code, 201)
        self.assertFalse(Attempt.objects.filter(exercise_slug=step.slug).latest("id").paused)

    def test_incomplete_text_rejected(self):
        payload = {**exam_payload(), "correct": LENGTH - 1}
        self.assertEqual(post_exam(self.client, payload).status_code, 400)

    def test_duplicate_is_idempotent_and_keeps_outcome(self):
        payload = exam_payload()
        first = post_exam(self.client, payload)
        second = post_exam(self.client, payload)
        self.assertEqual((first.status_code, second.status_code), (201, 200))
        self.assertTrue(second.json()["duplicate"])
        self.assertEqual(first.json()["exam"], second.json()["exam"])
        self.assertEqual(Attempt.objects.filter(exercise_slug=FIRST.slug).count(), 1)
        self.assertEqual(post_exam(self.client, {**payload, "paused": True}).status_code, 409)

    def test_duplicate_after_module_reset_still_answers(self):
        payload = exam_payload()
        post_exam(self.client, payload)
        self.client.post(reverse("reset_module", args=[1]))
        self.assertEqual(post_exam(self.client, payload).status_code, 200)


class ExamRotationTests(ExamTestBase):
    def test_every_attempt_gets_another_text_than_the_previous(self):
        seen = []
        for _ in range(8):
            response = self.client.get(reverse("exam_start"))
            self.assertContains(response, 'id="exercise"')
            exam = response.context["exercise"]
            if seen:
                self.assertNotEqual(exam.slug, seen[-1])
            seen.append(exam.slug)
            self.assertEqual(
                post_exam(self.client, exam_payload(exam, paused=True), exam.slug).status_code, 201
            )
        self.assertEqual(set(seen), set(EXAM_BY_SLUG))

    def test_same_text_as_last_attempt_redirects_to_start(self):
        self.pass_exam()
        response = self.client.get(reverse("exercise", args=[FIRST.slug]))
        self.assertRedirects(response, reverse("exam_start"), fetch_redirect_response=False)

    def test_reload_before_saving_keeps_the_text(self):
        one = self.client.get(reverse("exam_start")).context["exercise"].slug
        two = self.client.get(reverse("exam_start")).context["exercise"].slug
        self.assertEqual(one, two)


class DiplomaTests(ExamTestBase):
    def test_anonymous_is_redirected(self):
        self.client.logout()
        response = self.client.get(reverse("diploma"))
        self.assertEqual(response.status_code, 302)
        self.assertIn("/accounts/login/", response["Location"])

    def test_not_earned_shows_status_not_certificate(self):
        response = self.client.get(reverse("diploma"))
        self.assertContains(response, "Nog geen diploma")
        self.assertNotContains(response, 'class="diploma"')
        self.assertContains(response, "Start de eindopdracht")

    def test_earned_certificate_content(self):
        self.pass_exam(errors=MAX_ERRORS)
        response = self.client.get(reverse("diploma"))
        self.assertContains(response, 'class="diploma"')
        self.assertContains(response, "Typgeit-diploma")
        self.assertContains(response, "geen officieel certificaat")
        self.assertContains(response, 'id="diploma-name"')
        self.assertNotContains(response, "blind getypt")

    def test_first_pass_is_stable_after_worse_and_better_attempts(self):
        self.assertEqual(self.pass_exam(EXAM[1].slug, errors=MAX_ERRORS).status_code, 201)
        first = Attempt.objects.latest("id")
        Attempt.objects.filter(pk=first.pk).update(created_at="2026-01-05T10:00:00Z")
        self.pass_exam(EXAM[2].slug, errors=MAX_ERRORS + 5)  # mislukt
        self.pass_exam(EXAM[3].slug, active_ms=1000)  # beter en geslaagd
        response = self.client.get(reverse("diploma"))
        self.assertEqual(response.context["first"]["attempt"].pk, first.pk)
        self.assertEqual(response.context["best"]["attempt"].exercise_slug, EXAM[3].slug)
        self.assertContains(response, "5 januari 2026")

    def test_single_pass_has_no_separate_best(self):
        self.pass_exam()
        self.assertIsNone(self.client.get(reverse("diploma")).context["best"])

    def test_diploma_survives_module_reset_and_blocks_restart(self):
        self.pass_exam()
        self.client.post(reverse("reset_module", args=[1]))
        self.assertEqual(Attempt.objects.filter(exercise_slug=FIRST.slug).count(), 1)
        self.assertContains(self.client.get(reverse("diploma")), 'class="diploma"')
        response = self.client.get(reverse("exam_start"))
        self.assertTemplateUsed(response, "course/exam_locked.html")
        self.assertContains(response, "Bekijk je diploma")

    def test_total_reset_removes_diploma(self):
        self.pass_exam()
        response = self.client.get(reverse("reset_progress"))
        self.assertContains(response, "Je typgeit-diploma verdwijnt ook")
        self.client.post(reverse("reset_progress"))
        self.assertFalse(Attempt.objects.exists())
        self.assertContains(self.client.get(reverse("diploma")), "Nog geen diploma")

    def test_module_reset_page_mentions_diploma_stays(self):
        self.pass_exam()
        response = self.client.get(reverse("reset_module", args=[1]))
        self.assertContains(response, "diploma blijft staan")


class ExamIsolationTests(ExamTestBase):
    def test_exam_attempts_do_not_touch_route_practice_or_stars(self):
        from apps.course.views import _best_stars, _practice_counts, _route_state

        before = _route_state(self.user)["count"]
        self.pass_exam()
        self.assertEqual(_route_state(self.user)["count"], before)
        self.assertFalse(set(_practice_counts(self.user)) & set(EXAM_BY_SLUG))
        response = self.client.get(reverse("practice"))
        self.assertNotContains(response, FIRST.title)
        self.assertIn(FIRST.slug, _best_stars(self.user))  # alleen op slug, nergens getoond
        home = self.client.get(reverse("home"))
        self.assertNotContains(home, f"/oefening/{FIRST.slug}/")

    def test_progress_titles_exam_attempts(self):
        self.pass_exam()
        self.assertContains(self.client.get(reverse("progress")), f"Eindopdracht · {FIRST.title}")

    def test_entries_follow_state(self):
        home = self.client.get(reverse("home"))
        self.assertContains(home, 'data-exam-status="available"')
        self.assertContains(home, "Start de eindopdracht")
        self.pass_exam()
        for name in ("home", "progress"):
            page = self.client.get(reverse(name))
            self.assertContains(page, 'data-exam-status="earned"')
            self.assertContains(page, "Naar mijn diploma")
        self.client.post(reverse("reset_module", args=[1]))
        self.assertContains(self.client.get(reverse("home")), "kan pas weer")

    def test_locked_and_guest_entries(self):
        other = make_user("nieuw@example.com")
        self.client.force_login(other)
        home = self.client.get(reverse("home"))
        self.assertContains(home, 'data-exam-status="locked"')
        self.assertContains(home, f"Nog {len(STEPS)} opdrachten te gaan")
        self.client.logout()
        self.assertNotContains(self.client.get(reverse("home")), "typgeit-diploma</h2>")

    def test_explanation_and_privacy_mention_it(self):
        self.assertContains(self.client.get(reverse("explanation")), "geen officieel certificaat")
        self.assertContains(self.client.get(reverse("privacy")), "of je daarbij hebt gepauzeerd")

    def test_exam_page_explains_pause_rule_up_front(self):
        response = self.client.get(reverse("exam_start"))
        self.assertContains(response, "telt niet voor het diploma")
        self.assertContains(response, '"exam": true')


class PausedMigrationTests(TransactionTestCase):
    def test_existing_rows_get_paused_false(self):
        executor = MigrationExecutor(connection)
        executor.migrate([("course", "0003_tempo_reference")])
        old_apps = executor.loader.project_state([("course", "0003_tempo_reference")]).apps
        user = old_apps.get_model("auth", "User").objects.create(username="oud2")
        old_apps.get_model("course", "Attempt").objects.create(
            user=user,
            exercise_slug=STEPS[0].slug,
            active_ms=1000,
            correct_keystrokes=5,
            error_keystrokes=1,
            target_length=5,
            goal_version=2,
        )
        executor = MigrationExecutor(connection)
        executor.migrate(executor.loader.graph.leaf_nodes())
        migrated = Attempt.objects.get()
        self.assertEqual((migrated.correct_keystrokes, migrated.goal_version), (5, 2))
        self.assertIs(migrated.paused, False)
