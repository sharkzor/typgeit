from allauth.account.models import EmailAddress
from django.contrib.auth import get_user_model

User = get_user_model()
user = User.objects.create_user(
    username="e2e", email="e2e@example.com", password="geit-op-de-berg-42"
)
EmailAddress.objects.create(user=user, email="e2e@example.com", primary=True, verified=True)
