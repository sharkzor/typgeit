#!/bin/sh
# Voert migraties uit (veilig bij herhaling; wist geen gegevens) en start daarna het opgegeven commando.
set -eu

if [ "$#" -gt 0 ] && [ "$1" = "gunicorn" ]; then
    python manage.py migrate --noinput
fi

exec "$@"
