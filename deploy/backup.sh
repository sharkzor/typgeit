#!/usr/bin/env bash
# Maak een consistente SQLite-back-up (veilig tijdens gebruik) en kopieer die naar ./backups.
# Gebruik: deploy/backup.sh   (kopieer ./backups daarna ook naar een andere machine)
# Terugzetten: zie README (sectie Back-up en terugzetten).
set -euo pipefail
ROOT="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
cd "$ROOT"
name="typgeit-$(date +%Y%m%d-%H%M%S).sqlite3"
compose="$ROOT/deploy/compose.sh"
"$compose" exec -T typgeit python manage.py typgeit_backup "/data/backups/$name"
umask 077
mkdir -p backups
"$compose" cp "typgeit:/data/backups/$name" "backups/$name"
chmod 600 "backups/$name"
echo "Back-up: $ROOT/backups/$name (bevat accountgegevens: bewaar veilig, kopieer buiten deze host)"
