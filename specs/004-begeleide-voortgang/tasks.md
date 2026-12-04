# Taken: Begeleide voortgang en persoonlijk tempo

**Input**: [spec.md](spec.md), [plan.md](plan.md), [data-model.md](data-model.md), [contracts/](contracts/), [evidence.md](evidence.md)
Taken zijn pas `[X]` na uitgevoerd werk en controle. Kindvalidatie en uitrol op de thuisserver zijn bewust geen taken.

## Phase 1: Foundation

- [X] T001 Beoordelings- en tempologica (90% ongerond, staat per stap, wpm) in apps/course/guidance.py
- [X] T002 Migratie 0002: `attempt_id`, `goal_version`, uniciteit en `RouteAdvance` in apps/course/models.py en apps/course/migrations/
- [X] T003 [P] Gedeelde browserlogica (doel, tempo, gastopslag, uuid) in static/js/guidance.js

## Phase 2: US1 + US2 Eén herkansing en eerlijke voortgang (P1)

- [X] T004 [US1] `save_result`: attempt_id, idempotentie, beoordeling, staat en antwoordcontract in apps/course/views.py
- [X] T005 [US1] Keuze-endpoint `verder` en routegate voor directe URL's in apps/course/views.py, apps/course/urls.py
- [X] T006 [US2] `route_progress` met geoefend / doel gehaald / nog oefenen; laatste stap alleen bij doorgelaten in apps/course/route.py
- [X] T007 [US1] Resultaatpaneel, intro-uitleg, keuzeknop, verouderde antwoorden, opslagfout in static/js/exercise.js en templates/course/exercise.html
- [X] T008 [US2] Statuslabels en links in templates/course/home.html, progress.html, practice.html
- [X] T009 [US4] Gast: sessionStorage-begeleiding en melding bij niet-beschikbare opslag in static/js/exercise.js

## Phase 3: US3 Persoonlijk tempo (P2)

- [X] T010 [US3] Tempo-referentie en uitkomst (server en pagina) in apps/course/views.py, templates/course/exercise.html, practice.html; vaste momentopname in migratie 0003
- [X] T011 [US3] Tempo-element in resultaat, los van sterren, in static/js/exercise.js

## Phase 4: Tests, stijl en documentatie

- [X] T012 [P] Python-tests: grenzen, idempotentie, gate, oude data, privacy, tempo in apps/course/tests/test_guidance.py; bestaande tests bewust bijgewerkt
- [X] T013 [P] JS-tests in tests/js/guidance.test.js
- [X] T014 Browsertests: gast en account herkansing, keuze, direct URL, opslagfout, tempo, smal scherm in tests/e2e/typgeit.spec.js
- [X] T015 Stijl voor statuslabels, begeleidingskaart en tempo in static_src/input.css
- [X] T016 Privacy, README, specs 002/003-notitie, quickstart bijwerken
- [X] T017 Volledige validatie (ruff, Django, JS, CSS, e2e, migratiecontrole) en spec/taken bijwerken

## Eindcontrole

2026-12-04: 92 Django-tests, 17 JS-tests en 22 browsertests geslaagd, inclusief vertraagde
opslagantwoorden en tempovergelijking met twee tabs. Ruff, CSS-build en migratiecontrole schoon.
De hoofdagent heeft deze controles opnieuw uitgevoerd. Kindvalidatie en thuisuitrol blijven
buiten deze technische controle.

Productiecontainer afzonderlijk gebouwd en gestart op `127.0.0.1:18064` met eigen tijdelijk
volume en oude `0001`-gegevens. Migraties `0002`/`0003`, oude sterren/gegevens,
herkansing/keuze, opslagdeduplicatie, directe URL, proxyheaders, statische modules,
herstartpersistentie en consistente back-up gecontroleerd. Testcontainer, volume en eigen
image daarna verwijderd; geen bestaande gebruikersdata of thuisinstallatie gewijzigd.
