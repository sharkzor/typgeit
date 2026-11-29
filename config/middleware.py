import logging
import smtplib

from django.shortcuts import render

logger = logging.getLogger(__name__)


class MailFailureMiddleware:
    """Toon een duidelijke fout als een account-mail niet verstuurd kon worden.

    ATOMIC_REQUESTS draait de transactie al terug zodra de view een uitzondering geeft, dus er
    ontstaat geen half aangemaakt account en er wordt niet beweerd dat de mail is verstuurd.
    """

    def __init__(self, get_response):
        self.get_response = get_response

    def __call__(self, request):
        return self.get_response(request)

    def process_exception(self, request, exception):
        if request.path.startswith("/accounts/") and isinstance(
            exception, smtplib.SMTPException | OSError
        ):
            logger.error("Mail versturen mislukt: %s", type(exception).__name__)
            return render(request, "mail_error.html", status=503)
        return None
