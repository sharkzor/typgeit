from allauth.account.models import EmailAddress
from django.contrib.auth import get_user_model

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
):
    email = f"{name}@example.com"
    user = User.objects.create_user(username=name, email=email, password="geit-op-de-berg-42")
    EmailAddress.objects.create(user=user, email=email, primary=True, verified=True)
