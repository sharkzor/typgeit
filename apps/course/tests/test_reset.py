from django.contrib.auth import get_user_model
from django.test import Client, TestCase
from django.urls import reverse

from apps.course.models import Attempt, RouteAdvance
from apps.course.route import FINAL_TEXTS, MODULES, REPEATS_BY_MODULE, STEPS

from .test_app import PASSWORD, make_user

User = get_user_model()


def add_attempt(user, slug, correct=40, errors=0, version=2):
    return Attempt.objects.create(
        user=user,
        exercise_slug=slug,
        active_ms=1000,
        correct_keystrokes=correct,
        error_keystrokes=errors,
        target_length=correct,
        goal_version=version,
    )


def seed(user):
    """Pogingen op alle soorten onderdelen: route 1 en 2, herhaling 1 en 2, proef, lange tekst."""
    slugs = [
        "start-1-1",
        "start-1-2",
        "m2-1-1",
        "herhaal-1-1",
        "herhaal-2-1",
        "thuisrij-letters",
        FINAL_TEXTS[0].slug,
    ]
    for slug in slugs:
        add_attempt(user, slug)
    RouteAdvance.objects.create(user=user, exercise_slug="start-1-2")
    RouteAdvance.objects.create(user=user, exercise_slug="m2-1-1")


def counts(user):
    by_slug = {}
    for slug in Attempt.objects.filter(user=user).values_list("exercise_slug", flat=True):
        by_slug[slug] = by_slug.get(slug, 0) + 1
    return by_slug, set(
        RouteAdvance.objects.filter(user=user).values_list("exercise_slug", flat=True)
    )


class ResetProgressTests(TestCase):
    def setUp(self):
        self.user = make_user("kind@example.com")
        self.other = make_user("ander@example.com")
        seed(self.user)
        seed(self.other)
        self.client.force_login(self.user)

    def test_get_shows_counts_and_never_deletes(self):
        before = counts(self.user)
        page = self.client.get(reverse("reset_progress"))
        self.assertContains(page, "7 bewaarde pogingen")
        self.assertContains(page, "2 bewuste keuzes")
        self.assertContains(page, "Nee, terug")
        module = self.client.get(reverse("reset_module", args=[2]))
        self.assertContains(module, "Module 2 · ")
        self.assertContains(module, "2 bewaarde pogingen")
        self.assertContains(module, "1 bewuste keuze ")
        self.assertContains(module, "5 pogingen")
        self.assertEqual(counts(self.user), before)

    def test_total_reset_removes_only_own_progress_and_keeps_account(self):
        other_before = counts(self.other)
        response = self.client.post(reverse("reset_progress"), follow=True)
        self.assertRedirects(response, reverse("home"))
        self.assertContains(response, "Je voortgang is gewist")
        self.assertEqual(counts(self.user), ({}, set()))
        self.assertEqual(counts(self.other), other_before)
        self.assertTrue(User.objects.filter(pk=self.user.pk).exists())
        self.assertIn("_auth_user_id", self.client.session)
        self.assertContains(response, f"0 van {len(STEPS)} opdrachten geoefend")
        login = Client().post(
            reverse("account_login"), {"login": "kind@example.com", "password": PASSWORD}
        )
        self.assertEqual(login.status_code, 302)
        self.assertNotIn("/accounts/login/", login["Location"])

    def test_total_reset_clears_derived_state(self):
        add_attempt(self.user, "start-1-3", correct=5, errors=30, version=1)
        self.client.post(reverse("reset_progress"))
        home = self.client.get(reverse("home"))
        self.assertContains(home, f"0 van {len(STEPS)} opdrachten geoefend")
        self.assertNotContains(home, "Beste:")
        self.assertNotContains(home, "nog oefenen")
        self.assertEqual(self.client.get(reverse("exercise", args=["start-1-4"])).status_code, 200)
        progress = self.client.get(reverse("progress"))
        self.assertNotContains(progress, "Opnieuw beginnen")
        self.assertContains(progress, "Jouw avontuur begint hier.")

    def test_total_reset_removes_open_retry_gate(self):
        self.client.post(reverse("reset_progress"))
        add_attempt(self.user, "start-1-1", correct=5, errors=30, version=1)
        gated = self.client.get(reverse("exercise", args=["start-1-2"]))
        self.assertEqual(gated.status_code, 302)
        self.client.post(reverse("reset_progress"))
        self.assertEqual(self.client.get(reverse("exercise", args=["start-1-2"])).status_code, 200)

    def test_module_reset_scope_module_two(self):
        other_before = counts(self.other)
        self.client.post(reverse("reset_module", args=[2]))
        slugs, advances = counts(self.user)
        self.assertEqual(
            set(slugs),
            {"start-1-1", "start-1-2", "herhaal-1-1", "thuisrij-letters", FINAL_TEXTS[0].slug},
        )
        self.assertEqual(advances, {"start-1-2"})
        self.assertEqual(counts(self.other), other_before)

    def test_module_reset_scope_module_one_and_six(self):
        self.client.post(reverse("reset_module", args=[1]))
        slugs, advances = counts(self.user)
        self.assertEqual(
            set(slugs), {"m2-1-1", "herhaal-2-1", "thuisrij-letters", FINAL_TEXTS[0].slug}
        )
        self.assertEqual(advances, {"m2-1-1"})
        last = MODULES[-1]
        add_attempt(self.user, last.steps[0].slug)
        add_attempt(self.user, REPEATS_BY_MODULE[6][0].slug)
        self.client.post(reverse("reset_module", args=[6]))
        slugs, _ = counts(self.user)
        self.assertNotIn(last.steps[0].slug, slugs)
        self.assertNotIn(REPEATS_BY_MODULE[6][0].slug, slugs)
        self.assertIn("m2-1-1", slugs)

    def test_module_reset_moves_next_step_back_and_keeps_later_modules(self):
        Attempt.objects.filter(user=self.user).delete()
        RouteAdvance.objects.filter(user=self.user).delete()
        for step in MODULES[0].steps:
            add_attempt(self.user, step.slug)
        add_attempt(self.user, "m2-1-1")
        state = self.client.get(reverse("home")).context["state"]
        self.assertEqual(state["next"].slug, "m2-1-2")
        self.client.post(reverse("reset_module", args=[1]))
        state = self.client.get(reverse("home")).context["state"]
        self.assertEqual(state["next"].slug, "start-1-1")
        self.assertEqual(state["modules"][1]["count"], 0)
        self.assertEqual(state["modules"][2]["count"], 1)
        self.assertEqual(state["done"], {"m2-1-1"})

    def test_module_reset_leaves_no_gate_from_wiped_steps(self):
        Attempt.objects.filter(user=self.user).delete()
        RouteAdvance.objects.filter(user=self.user).delete()
        add_attempt(self.user, "start-1-2", correct=5, errors=30, version=1)
        gated = self.client.get(reverse("exercise", args=["start-1-3"]))
        self.assertEqual(gated.status_code, 302)
        self.client.post(reverse("reset_module", args=[1]))
        self.assertEqual(self.client.get(reverse("exercise", args=["start-1-3"])).status_code, 200)

    def test_zero_case_and_double_post(self):
        self.client.post(reverse("reset_progress"))
        page = self.client.get(reverse("reset_progress"))
        self.assertContains(page, "Er is niets te wissen")
        self.assertNotContains(page, "btn-danger")
        module = self.client.get(reverse("reset_module", args=[3]))
        self.assertContains(module, "Er is niets te wissen")
        self.assertNotContains(module, "btn-danger")
        again = self.client.post(reverse("reset_progress"), follow=True)
        self.assertEqual(again.status_code, 200)
        self.assertContains(again, "Er was niets te wissen")
        self.assertEqual(counts(self.other)[0] != {}, True)

    def test_only_proefoefeningen_total_reset_possible(self):
        Attempt.objects.filter(user=self.user).exclude(exercise_slug="thuisrij-letters").delete()
        RouteAdvance.objects.filter(user=self.user).delete()
        self.assertContains(self.client.get(reverse("reset_module", args=[1])), "niets te wissen")
        self.assertContains(self.client.get(reverse("reset_progress")), "1 bewaarde poging")

    def test_invalid_module_is_404_and_deletes_nothing(self):
        before = counts(self.user)
        for number in (0, 7, 99):
            self.assertEqual(
                self.client.get(reverse("reset_module", args=[number])).status_code, 404
            )
            self.assertEqual(
                self.client.post(reverse("reset_module", args=[number])).status_code, 404
            )
        self.assertEqual(counts(self.user), before)

    def test_post_requires_csrf(self):
        strict = Client(enforce_csrf_checks=True)
        strict.force_login(self.user)
        before = counts(self.user)
        self.assertEqual(strict.post(reverse("reset_progress")).status_code, 403)
        self.assertEqual(strict.post(reverse("reset_module", args=[1])).status_code, 403)
        self.assertEqual(counts(self.user), before)
        page = strict.get(reverse("reset_progress"))
        self.assertContains(page, "csrfmiddlewaretoken")

    def test_anonymous_is_redirected_and_other_methods_refused(self):
        anonymous = Client()
        for name, args in (("reset_progress", []), ("reset_module", [1])):
            for method in (anonymous.get, anonymous.post):
                response = method(reverse(name, args=args))
                self.assertEqual(response.status_code, 302)
                self.assertIn("/accounts/login/", response["Location"])
        self.assertEqual(self.client.delete(reverse("reset_progress")).status_code, 405)
        self.assertEqual(counts(self.user)[0] != {}, True)

    def test_progress_page_offers_calm_options_per_module(self):
        page = self.client.get(reverse("progress"))
        self.assertContains(page, "<summary>Opnieuw beginnen</summary>", html=True)
        self.assertContains(page, reverse("reset_progress"))
        for module in MODULES:
            self.assertContains(page, f"Module {module.number} · {module.title}</a>")
            self.assertContains(page, reverse("reset_module", args=[module.number]))
