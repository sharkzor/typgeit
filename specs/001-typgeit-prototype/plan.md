# Implementatieplan: Typgeit prototype

**Spec**: [spec.md](spec.md) · **Invoer**: `.specify/assessments/typcursus/technical-context.md`
**Status**: afgebakend bouwprototype; geen gevalideerde cursus, geen publieke vrijgave.

## Samenvatting

Django-webapp (server-rendered templates) met Tailwind-CSS en een klein stuk
dependency-vrije browser-JavaScript voor toetsfeedback. Accounts via
django-allauth (e-mail + wachtwoord, verplichte e-mailverificatie). SQLite op een
gemonteerd volume. Gunicorn + WhiteNoise in een niet-root Linux-container.
HTMX is bewust niet gebruikt: geen interactie die het nodig maakt.

## Technische context

- **Taal**: Python ≥3.12 (container 3.15.2, lokaal 3.15.0), JavaScript (ES modules, geen bundler).
- **Dependencies** (gecontroleerd 2026-11-28 via PyPI/npm): Django 6.1.3, django-allauth 65.23.0,
  gunicorn 27.0.1, whitenoise 6.12.0, ruff 0.17.6; npm: tailwindcss + @tailwindcss/cli 4.3.5,
  @playwright/test 1.65.1.
- **Opslag**: SQLite (`TYPGEIT_DATA_DIR`, WAL, busy-timeout). Back-up via `sqlite3 .backup`/`VACUUM INTO`.
- **Tests**: Django `manage.py test`, `node --test` voor typlogica, Playwright smoke.
- **Doel**: Linux-container op Ubuntu; ontwikkeling op macOS.
- **Beperkingen**: eerste kleine gebruikersaantallen; geen bewezen limiet. Eén gunicorn-proces met threads.

## Constitution check (concept)

Privacy: geen getypte tekst opgeslagen, geen trackers/CDN's, accountverwijdering. Toegankelijkheid:
toetsenbord, focus, niet-kleur-alleen feedback, reduced-motion. Kindwelzijn: geen druk, geen
vergelijking, geen diploma. Onderzoek: geen leerclaims. Geslaagd.

## Structuur

```text
manage.py  pyproject.toml  requirements.txt  package.json
config/            settings, urls, wsgi, config-checks
apps/course/       Exercise-catalogus, Attempt-model, views, tests
templates/         base, course, account/ (allauth, Nederlands)
static_src/        tailwind input.css, js/ (typing-engine.js, exercise.js)
static/            gebouwde CSS + JS (CSS wordt gebouwd, niet gecommit)
tests/e2e/         Playwright
tests/js/          node:test
deploy/            setup.sh, entrypoint.sh, backup.sh, env.example
Dockerfile  docker-compose.yml  README.md
```

## Ontwerpkeuzes

Zie [research.md](research.md), [data-model.md](data-model.md), [contracts/](contracts/).
