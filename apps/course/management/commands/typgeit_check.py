import smtplib
import sqlite3
import sys

import django
from django.conf import settings
from django.core.mail import EmailMessage, get_connection
from django.core.management import call_command
from django.core.management.base import BaseCommand, CommandError


class Command(BaseCommand):
    help = "Controleer configuratie, SQLite-runtimeversie en (op verzoek) SMTP."

    def add_arguments(self, parser):
        parser.add_argument(
            "--smtp-connect",
            action="store_true",
            help="Maak verbinding en meld aan bij de SMTP-server (geen mail).",
        )
        parser.add_argument(
            "--send-test-mail",
            metavar="ADRES",
            help="Verstuur bewust één testmail naar dit adres.",
        )

    def handle(self, *args, **options):
        db = settings.DATABASES["default"]
        self.stdout.write(f"Python        : {sys.version.split()[0]}")
        self.stdout.write(f"Django        : {django.get_version()}")
        self.stdout.write(f"SQLite runtime: {sqlite3.sqlite_version}")
        self.stdout.write(f"Database      : {db['NAME']}")
        self.stdout.write(f"DEBUG         : {settings.DEBUG}")
        self.stdout.write(f"Mailbackend   : {settings.EMAIL_BACKEND}")
        if settings.EMAIL_HOST:
            security = (
                "SSL"
                if settings.EMAIL_USE_SSL
                else "STARTTLS"
                if settings.EMAIL_USE_TLS
                else "GEEN"
            )
            self.stdout.write(
                f"SMTP          : {settings.EMAIL_HOST}:{settings.EMAIL_PORT} ({security}), "
                f"gebruiker {'ingesteld' if settings.EMAIL_HOST_USER else 'ontbreekt'}, "
                f"wachtwoord {'ingesteld' if settings.EMAIL_HOST_PASSWORD else 'ontbreekt'}"
            )
            if security == "GEEN":
                raise CommandError("SMTP zonder versleuteling wordt niet ondersteund.")
        self.stdout.write(f"Afzender      : {settings.DEFAULT_FROM_EMAIL}")

        call_command(
            "check",
            deploy=not settings.DEBUG,
            fail_level="WARNING" if not settings.DEBUG else "ERROR",
        )
        call_command("migrate", check=True, verbosity=0)
        self.stdout.write(self.style.SUCCESS("Configuratie- en migratiecontrole geslaagd."))

        if options["smtp_connect"] or options["send_test_mail"]:
            if not settings.EMAIL_HOST:
                raise CommandError("TYPGEIT_EMAIL_HOST is niet gezet; SMTP-test overgeslagen.")
            try:
                connection = get_connection(fail_silently=False)
                connection.open()
                self.stdout.write(self.style.SUCCESS("SMTP-verbinding en aanmelding geslaagd."))
                if options["send_test_mail"]:
                    EmailMessage(
                        "[typgeit] testmail",
                        "Dit is een testmail van typgeit. Als je dit leest, werkt SMTP.",
                        settings.DEFAULT_FROM_EMAIL,
                        [options["send_test_mail"]],
                        connection=connection,
                    ).send()
                    self.stdout.write(self.style.SUCCESS("Testmail aangeboden aan de server."))
                connection.close()
            except (smtplib.SMTPException, OSError) as exc:
                raise CommandError(f"SMTP-test mislukt: {type(exc).__name__}: {exc}") from exc
