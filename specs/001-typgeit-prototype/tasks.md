# Taken: Typgeit prototype

**Invoer**: `specs/001-typgeit-prototype/` (spec, plan, research, data-model, contracts)
Formaat: `[ID] [P?] [Story] omschrijving`

## Fase 1: Setup
- [X] T001 Python-manifest `pyproject.toml`, `requirements.txt` (gepind), `package.json`, `.gitignore`, `.dockerignore`
- [X] T002 Django-project `config/` (settings via env, productiechecks, urls) en `manage.py`
- [X] T003 Ruff-configuratie en Tailwind-build

## Fase 2: Fundament
- [X] T004 `apps/course`: oefeningencatalogus, `Attempt`-model + migratie
- [X] T005 Basistemplate, geitenthema, CSS (focus, contrast, reduced motion), mascotte (inline SVG)
- [X] T006 Healthcheck en `typgeit_check`-beheercommando (SQLite-runtimeversie, config)

## Fase 3: US1 Prettig oefenen (P1)
- [X] T007 [US1] `typing-engine.js` (pure logica: toetsen, correctie, pauze, nauwkeurigheid) + `node:test`
- [X] T008 [US1] Oefenscherm, uitleg, directe feedback, pauze/hervat, herhalen, resultaatpaneel
- [X] T009 [US1] Dashboard met oefenlijst en prototype-/beperkte-aanbodmelding

## Fase 4: US2 Voortgang (P2)
- [X] T010 [US2] allauth-config (e-mailverificatie verplicht, e-mail login, geen leeftijdsveld) + NL-sjablonen
- [X] T011 [US2] Resultaat-POST-endpoint met validatie; opslagfoutmelding in UI
- [X] T012 [US2] Voortgangspagina (eigen data), privacypagina, accountverwijdering
- [X] T013 [US2] Django-tests: auth/mail, isolatie, ongeldige invoer, verwijdering, lessen

## Fase 5: US3 Installatie (P3)
- [X] T014 [US3] Dockerfile, compose, entrypoint (migrate, gunicorn, nonroot)
- [X] T015 [US3] `deploy/setup.sh` (interactief, geheimen verborgen, geen overschrijven, `--check`, `--test-mail` opt-in)
- [X] T016 [US3] Back-up/herstelscript + README

## Fase 6: Validatie
- [X] T017 Playwright smoke-/flowtest
- [ ] T018 Lint, tests, CSS-build, migraties, `check --deploy`, browsercontrole uitgevoerd; containerbuild/-run NIET uitgevoerd (Docker-daemon niet beschikbaar op de ontwikkelmachine) en daarom open
