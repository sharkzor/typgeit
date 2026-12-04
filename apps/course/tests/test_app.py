import json
import re
import smtplib
import uuid
from pathlib import Path

from allauth.account.models import EmailAddress
from django.conf import settings
from django.contrib.auth import get_user_model
from django.core import mail
from django.core.cache import cache
from django.core.mail.backends.base import BaseEmailBackend
from django.core.management import call_command
from django.core.management.base import CommandError
from django.test import Client, SimpleTestCase, TestCase, TransactionTestCase, override_settings
from django.urls import reverse

from apps.course.exercises import EXERCISES, get_exercise
from apps.course.models import Attempt

User = get_user_model()
SLUG = "thuisrij-letters"
PASSWORD = "geit-op-de-berg-42"


def make_user(email, verified=True):
    user = User.objects.create_user(username=email.split("@")[0], email=email, password=PASSWORD)
    EmailAddress.objects.create(user=user, email=email, primary=True, verified=verified)
    return user


def good_payload(slug=SLUG, **overrides):
    payload = {
        "active_ms": 12345,
        "correct": len(get_exercise(slug).text),
        "errors": 2,
    }
    payload.update(overrides)
    return payload


def post_result(client, payload, slug=SLUG):
    if isinstance(payload, dict) and "attempt_id" not in payload and "active_ms" in payload:
        payload = {**payload, "attempt_id": str(uuid.uuid4())}
    body = payload if isinstance(payload, str | bytes) else json.dumps(payload)
    return client.post(
        reverse("save_result", args=[slug]), data=body, content_type="application/json"
    )


class AnonymousLessonTests(TestCase):
    def test_home_lists_all_exercises_and_prototype_notice(self):
        response = self.client.get(reverse("home"))
        self.assertContains(response, "nog niet getoetst met kinderen")
        for exercise in EXERCISES:
            self.assertContains(response, exercise.title)

    def test_every_exercise_is_available_without_account(self):
        for exercise in EXERCISES:
            response = self.client.get(reverse("exercise", args=[exercise.slug]))
            self.assertEqual(response.status_code, 200)
            self.assertContains(response, 'data-can-save="false"')
            self.assertContains(response, "Pauze")

    def test_exercise_texts_are_typeable_single_characters(self):
        for exercise in EXERCISES:
            self.assertTrue(exercise.text.isprintable())
            self.assertNotIn("  ", exercise.text)

    def test_unknown_exercise_is_404(self):
        self.assertEqual(self.client.get("/oefening/bestaat-niet/").status_code, 404)

    def test_anonymous_cannot_save_and_nothing_is_stored(self):
        response = post_result(self.client, good_payload())
        self.assertEqual(response.status_code, 403)
        self.assertFalse(response.json()["saved"])
        self.assertEqual(Attempt.objects.count(), 0)

    def test_progress_requires_login(self):
        response = self.client.get(reverse("progress"))
        self.assertEqual(response.status_code, 302)
        self.assertIn(reverse("account_login"), response.url)

    def test_healthz_and_privacy(self):
        self.assertEqual(self.client.get("/healthz").content, b"ok")
        self.assertContains(self.client.get(reverse("privacy")), "geen bewijs")


class SaveResultTests(TestCase):
    def setUp(self):
        self.user = make_user("kind@example.com")
        self.client.force_login(self.user)

    def test_valid_result_is_saved_for_session_user(self):
        response = post_result(self.client, good_payload())
        self.assertEqual(response.status_code, 201)
        attempt = Attempt.objects.get()
        self.assertEqual(attempt.user, self.user)
        self.assertEqual(attempt.error_keystrokes, 2)
        self.assertEqual(attempt.target_length, len(get_exercise(SLUG).text))

    def test_unverified_user_cannot_save(self):
        other = make_user("nieuw@example.com", verified=False)
        self.client.force_login(other)
        self.assertEqual(post_result(self.client, good_payload()).status_code, 403)
        self.assertEqual(Attempt.objects.count(), 0)

    def test_invalid_payloads_are_rejected(self):
        full = len(get_exercise(SLUG).text)
        bad = [
            "geen json",
            b"\xff\xfe",
            "[1,2,3]",
            good_payload(correct=full - 1),
            good_payload(correct=full + 5),
            good_payload(active_ms=0),
            good_payload(active_ms=10**9),
            good_payload(errors=-1),
            good_payload(errors=100000),
            good_payload(errors="2"),
            good_payload(errors=1.5),
            good_payload(errors=True),
            {**good_payload(), "user_id": 999},
            {"active_ms": 5, "correct": full},
            {**good_payload(), "typed_text": "geheim"},
            "x" * 5000,
        ]
        for payload in bad:
            with self.subTest(payload=str(payload)[:60]):
                response = post_result(self.client, payload)
                self.assertEqual(response.status_code, 400)
                self.assertFalse(response.json()["saved"])
        self.assertEqual(Attempt.objects.count(), 0)

    def test_unknown_exercise_and_get_not_allowed(self):
        self.assertEqual(post_result(self.client, good_payload(), "nope").status_code, 404)
        self.assertEqual(self.client.get(reverse("save_result", args=[SLUG])).status_code, 405)

    def test_csrf_is_enforced(self):
        client = Client(enforce_csrf_checks=True)
        client.force_login(self.user)
        self.assertEqual(post_result(client, good_payload()).status_code, 403)
        self.assertEqual(Attempt.objects.count(), 0)


class ProgressIsolationTests(TestCase):
    def test_users_only_see_own_results(self):
        alice, bob = make_user("alice@example.com"), make_user("bob@example.com")
        Attempt.objects.create(
            user=alice,
            exercise_slug="bovenrij",
            active_ms=4000,
            correct_keystrokes=38,
            error_keystrokes=1,
            target_length=38,
        )
        Attempt.objects.create(
            user=bob,
            exercise_slug=SLUG,
            active_ms=9999,
            correct_keystrokes=41,
            error_keystrokes=7,
            target_length=41,
        )
        self.client.force_login(alice)
        page = self.client.get(reverse("progress"))
        self.assertContains(page, get_exercise("bovenrij").title)
        self.assertNotContains(page, get_exercise(SLUG).title)
        self.assertNotContains(page, "bob@example.com")
        self.assertContains(page, 'aria-label="5 van 5 sterren"')
        self.assertContains(page, "Beker verdiend!")
        self.assertNotContains(page, "Nauwkeurigheid")
        home = self.client.get(reverse("home"))
        self.assertContains(home, "1× geoefend")


class RatingTests(SimpleTestCase):
    def test_completed_attempt_ratings_include_boundaries_and_ignore_time(self):
        for correct, errors, expected in [
            (1, 200, 1),
            (59, 41, 1),
            (60, 40, 2),
            (74, 26, 2),
            (75, 25, 3),
            (84, 16, 3),
            (85, 15, 4),
            (94, 6, 4),
            (95, 5, 5),
            (100, 0, 5),
            (189, 11, 5),
        ]:
            for active_ms in (1000, 600000):
                with self.subTest(correct=correct, errors=errors, active_ms=active_ms):
                    attempt = Attempt(
                        correct_keystrokes=correct,
                        error_keystrokes=errors,
                        active_ms=active_ms,
                    )
                    self.assertEqual(attempt.stars, expected)


class AccountFlowTests(TestCase):
    def setUp(self):
        cache.clear()  # allauth-ratelimits staan in de cache

    def signup(self, email="ouder@example.com"):
        return self.client.post(
            reverse("account_signup"),
            {"email": email, "password1": PASSWORD, "password2": PASSWORD},
        )

    def test_signup_form_has_no_age_or_birthdate_field(self):
        response = self.client.get(reverse("account_signup"))
        self.assertEqual(set(response.context["form"].fields), {"email", "password1", "password2"})

    def test_signup_sends_confirmation_and_requires_verification(self):
        response = self.signup()
        self.assertEqual(response.status_code, 302)
        self.assertEqual(len(mail.outbox), 1)
        self.assertEqual(mail.outbox[0].to, ["ouder@example.com"])
        self.assertFalse(EmailAddress.objects.get(email="ouder@example.com").verified)

        login = self.client.post(
            reverse("account_login"), {"login": "ouder@example.com", "password": PASSWORD}
        )
        self.assertNotIn("_auth_user_id", self.client.session)
        self.assertEqual(login.status_code, 302)
        self.assertEqual(post_result(self.client, good_payload()).status_code, 403)

    def test_confirmation_link_enables_login_and_saving(self):
        self.signup()
        link = re.search(r"https?://[^/\s]+(/accounts/confirm-email/[^\s]+/)", mail.outbox[0].body)
        self.assertIsNotNone(link)
        self.assertEqual(self.client.post(link.group(1)).status_code, 302)
        self.assertTrue(EmailAddress.objects.get(email="ouder@example.com").verified)

        fresh = Client()
        fresh.post(reverse("account_login"), {"login": "ouder@example.com", "password": PASSWORD})
        self.assertIn("_auth_user_id", fresh.session)
        self.assertEqual(post_result(fresh, good_payload()).status_code, 201)

        fresh.post(reverse("account_logout"))
        self.assertNotIn("_auth_user_id", fresh.session)
        fresh.post(reverse("account_login"), {"login": "ouder@example.com", "password": PASSWORD})
        self.assertContains(fresh.get(reverse("progress")), get_exercise(SLUG).title)

    def test_invalid_confirmation_key_does_not_verify(self):
        self.signup()
        self.client.post("/accounts/confirm-email/ongeldige-sleutel/")
        self.assertFalse(EmailAddress.objects.get(email="ouder@example.com").verified)

    def test_duplicate_signup_does_not_create_second_account(self):
        make_user("ouder@example.com")
        self.signup()
        self.assertEqual(User.objects.filter(email="ouder@example.com").count(), 1)

    def test_two_signups_work_without_username(self):
        self.signup("een@example.com")
        self.signup("twee@example.com")
        self.assertEqual(User.objects.count(), 2)

    def test_password_reset_sends_mail(self):
        make_user("ouder@example.com")
        self.client.post(reverse("account_reset_password"), {"email": "ouder@example.com"})
        self.assertEqual(len(mail.outbox), 1)
        self.assertIn("/password/reset/key/", mail.outbox[0].body)

    @override_settings(EMAIL_BACKEND="apps.course.mail.UnconfiguredEmailBackend")
    def test_mail_failure_shows_error_and_creates_no_account(self):
        response = self.signup()
        self.assertEqual(response.status_code, 503)
        self.assertContains(response, "kon niet worden verstuurd", status_code=503)
        self.assertEqual(User.objects.count(), 0)

    @override_settings(EMAIL_BACKEND="apps.course.tests.test_app.SmtpDownBackend")
    def test_smtp_exception_is_reported_as_failure(self):
        response = self.signup("x@example.com")
        self.assertEqual(response.status_code, 503)
        self.assertEqual(User.objects.count(), 0)


class SmtpDownBackend(BaseEmailBackend):
    def send_messages(self, email_messages):
        raise smtplib.SMTPConnectError(421, "niet bereikbaar")


class DeleteAccountTests(TestCase):
    def test_wrong_password_keeps_account(self):
        user = make_user("kind@example.com")
        self.client.force_login(user)
        response = self.client.post(reverse("delete_account"), {"password": "fout"})
        self.assertEqual(response.status_code, 400)
        self.assertTrue(User.objects.filter(pk=user.pk).exists())

    def test_delete_removes_user_results_and_addresses_only_for_self(self):
        user, other = make_user("kind@example.com"), make_user("ander@example.com")
        for u in (user, other):
            Attempt.objects.create(
                user=u,
                exercise_slug=SLUG,
                active_ms=1000,
                correct_keystrokes=41,
                error_keystrokes=0,
                target_length=41,
            )
        self.client.force_login(user)
        response = self.client.post(reverse("delete_account"), {"password": PASSWORD})
        self.assertEqual(response.status_code, 302)
        self.assertFalse(User.objects.filter(pk=user.pk).exists())
        self.assertFalse(Attempt.objects.filter(user_id=user.pk).exists())
        self.assertFalse(EmailAddress.objects.filter(email="kind@example.com").exists())
        self.assertEqual(Attempt.objects.filter(user=other).count(), 1)
        self.assertNotIn("_auth_user_id", self.client.session)

    def test_delete_requires_login(self):
        self.assertEqual(self.client.post(reverse("delete_account")).status_code, 302)


class ManagementCommandTests(TransactionTestCase):
    def test_backup_writes_consistent_copy_and_refuses_overwrite(self):
        make_user("kind@example.com")
        target = Path(settings.BASE_DIR) / "data" / "test-backup.sqlite3"
        target.unlink(missing_ok=True)
        try:
            call_command("typgeit_backup", target, verbosity=0)
            import sqlite3

            with sqlite3.connect(target) as db:
                count = db.execute("select count(*) from auth_user").fetchone()[0]
            self.assertEqual(count, 1)
            with self.assertRaises(CommandError):
                call_command("typgeit_backup", target, verbosity=0)
        finally:
            target.unlink(missing_ok=True)
