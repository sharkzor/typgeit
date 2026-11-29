# Quickstart / validatie: 003

## Code

```sh
export TYPGEIT_DEBUG=1 TYPGEIT_DATA_DIR=data/unittest
uv run ruff check . && uv run ruff format --check .
uv run manage.py test && npm run test:js
npm run build:css && npx playwright test      # poort 8765, eigen data/e2e
```

Resultaat 2026-11-29: Django 64 OK · JS 10 OK · Playwright 14 OK · ruff schoon.

## Docker (eigen project, loopback-poort 18063)

```sh
deploy/setup.sh --config-only --non-interactive --config data/x/typgeit.env --compose-env data/x/compose.env \
  --no-smtp --url https://typgeit-test.example.test --bind 127.0.0.1 --port 18063
export TYPGEIT_IMAGE=typgeit:test TYPGEIT_COMPOSE_PROJECT=typgeit-test \
  TYPGEIT_ENV_FILE=$PWD/data/x/typgeit.env TYPGEIT_COMPOSE_ENV=$PWD/data/x/compose.env
docker build -t typgeit:test . && deploy/compose.sh up -d
```

Waargenomen (Docker 29.8.2): container *healthy*, `127.0.0.1:18063->8000`; `check --deploy` zonder
problemen; `migrate --check` 0; `/healthz` 200 met toegestane Host; CSS 200; zonder `X-Forwarded-Proto`
301 naar https, met header 200 (geen lus); onbekende Host 400; verkeerde Origin 403; cookies `Secure`,
HSTS aanwezig; bevestigingslinks `https://…`; gebruiker bleef na `restart`; `deploy/backup.sh` gaf een
bestand (600) met `integrity_check ok`, hersteld in een apart testvolume met dezelfde gebruiker.
Ongeldige setup-invoer (http, kort domein, pad, poort 99999, bind 300.1.1.1, netwerk `bad/name`)
werd geweigerd; bestaande secret bleef gelijk bij herhaling en `--reconfigure`.
Opruimen: `deploy/compose.sh down -v`, testvolume en testimage verwijderd.

## Niet gedaan

Geen kindertest, geen echte NPM/DNS/SMTP, geen uitrol op de thuisserver, geen belastingtest.
