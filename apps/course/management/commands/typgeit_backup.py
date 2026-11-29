from pathlib import Path

from django.core.management.base import BaseCommand, CommandError
from django.db import connection


class Command(BaseCommand):
    help = (
        "Maak een consistente SQLite-back-up (veilig tijdens gebruik) naar het opgegeven bestand."
    )

    def add_arguments(self, parser):
        parser.add_argument("destination", type=Path)

    def handle(self, *args, **options):
        destination = options["destination"]
        if destination.exists():
            raise CommandError(f"{destination} bestaat al; kies een nieuwe bestandsnaam.")
        destination.parent.mkdir(parents=True, exist_ok=True)
        connection.ensure_connection()
        import sqlite3

        target = sqlite3.connect(destination)
        try:
            connection.connection.backup(target)
        finally:
            target.close()
        destination.chmod(0o600)
        self.stdout.write(self.style.SUCCESS(f"Back-up geschreven naar {destination}"))
