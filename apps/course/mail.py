from django.core.mail.backends.base import BaseEmailBackend


class UnconfiguredEmailBackend(BaseEmailBackend):
    """Productie zonder SMTP-configuratie: faal luid in plaats van mail stil weg te gooien."""

    def send_messages(self, email_messages):
        raise ConnectionError("E-mail is niet geconfigureerd (TYPGEIT_EMAIL_HOST ontbreekt).")
