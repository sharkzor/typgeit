from allauth.account.models import EmailAddress
from django.contrib.auth import get_user_model

from apps.course.guidance import GOAL_VERSION
from apps.course.models import Attempt
from apps.course.route import STEPS

User = get_user_model()
# Eigen accounts per scenario, zodat voortgang niet tussen tests lekt.
for name in (
    "e2e",
    "e2e-retry",
    "e2e-gate",
    "e2e-final",
    "e2e-error",
    "e2e-late",
    "e2e-tabs",
    "e2e-strict",
    "e2e-stars",
    "e2e-return",
    "e2e-reset-module",
    "e2e-reset-total",
    "e2e-reset-look",
    "e2e-exam-locked",
    "e2e-exam-pass",
    "e2e-exam-fail",
    "e2e-exam-mobile",
):
    email = f"{name}@example.com"
    user = User.objects.create_user(username=name, email=email, password="geit-op-de-berg-42")
    EmailAddress.objects.create(user=user, email=email, primary=True, verified=True)
    if name.startswith("e2e-exam-") and name != "e2e-exam-locked":
        # Complete route: alle stappen vrijgegeven, in één query.
        Attempt.objects.bulk_create(
            Attempt(
                user=user,
                exercise_slug=step.slug,
                active_ms=1000,
                correct_keystrokes=len(step.text),
                error_keystrokes=0,
                target_length=len(step.text),
                goal_version=GOAL_VERSION,
            )
            for step in STEPS
        )
