# Taken: Volledige QWERTY-cursus en thuishosting

**Input**: [spec.md](spec.md), [plan.md](plan.md), [data-model.md](data-model.md), [research.md](research.md), [contracts/](contracts/), [quickstart.md](quickstart.md)
Taken zijn pas `[X]` na uitgevoerd werk en controle. Kindparticipatie en uitrol op de thuisserver zijn bewust geen taken.

## Phase 1: Setup

- [X] T001 Ruff-uitzondering voor lange inhoudsregels in pyproject.toml
- [X] T002 [P] Stabiele slugs en bestaande 24 + 6 legacy-oefeningen vastleggen in apps/course/tests/test_curriculum.py

## Phase 2: Foundation

- [X] T003 Algemeen routemodel (modules, momenten, Step, Practice, route_progress, lookup) in apps/course/route.py
- [X] T004 [P] Vingertabel voor alle QWERTY-toetsen en Shift-hulp in apps/course/curriculum.py
- [X] T005 [P] QWERTY-toetsenbordschema en toetsafbeelding in apps/course/keyboard.py

## Phase 3: US1 De volledige toetsopbouw volgen (P1)

- [X] T006 [US1] Modules 2–6 (28 momenten, 112 stappen) in apps/course/content_route.py
- [X] T007 [US1] Route-home met zes inklapbare modules in templates/course/home.html en apps/course/views.py
- [X] T008 [US1] Toetsenbord- en vingerhulp (optioneel, toegankelijk, mobiel) in templates/course/_keyboard.html, static/js/exercise.js, static_src/input.css
- [X] T009 [US1] Inhoudsinvarianten (cumulatieve tekens, opwarmers, terugkeer, q/x, vingers) in apps/course/tests/test_curriculum.py
- [X] T010 [US1] Woordenlijstcontrole en handmatige leesronde in apps/course/lexicon.py
- [X] T011 [US1] Browsertests moduleovergang, Shift en leestekens in tests/e2e/typgeit.spec.js

## Phase 4: US2 Blijven oefenen (P1)

- [X] T012 [US2] 18 herhalingen en 6 lange teksten in apps/course/content_repeat.py
- [X] T013 [US2] Herhaalhub en oefenpagina in apps/course/views.py, apps/course/urls.py, templates/course/practice.html, templates/course/exercise.html
- [X] T014 [US2] Browsertest herhaalhub en lange tekst zonder effect op routetelling in tests/e2e/typgeit.spec.js

## Phase 5: US3 Eigen voortgang (P2)

- [X] T015 [US3] Voortgang per module en totaal, suggestie, alles-klaar in apps/course/route.py, templates/course/progress.html
- [X] T016 [US3] Tests: isolatie, duplicaten, buiten volgorde, herhalingen en legacy tellen niet, volledig, gast in apps/course/tests/test_curriculum.py

## Phase 6: US4 Thuis hosten achter bestaande NPM (P1)

- [X] T017 [US4] docker-compose.yml (poort 8063, image-variabele) en docker-compose.proxy-network.yml (geen extra services)
- [X] T018 [US4] Setup met validatie, geheimen behouden, back-ups, NPM-uitleg in deploy/setup.sh
- [X] T019 [P] [US4] deploy/compose.sh (--env-file, netwerkoverride, nooit sourcen) en deploy/backup.sh
- [X] T020 [US4] SECURE_REDIRECT_EXEMPT voor /healthz in config/settings.py; `--no-control-socket` in Dockerfile
- [X] T021 [P] [US4] Placeholdervoorbeelden deploy/env.example en deploy/compose.env.example
- [X] T022 [US4] Geheimen, back-ups en tijdelijke bestanden uitsluiten in .gitignore en .dockerignore
- [X] T023 [US4] Echte Docker-validatie (build, run, health, proxyheaders, herstart, back-up/herstel) volgens quickstart.md
- [X] T024 [US4] README met NPM-koppeling, back-up, validatie, operatorchecklist en beperkingen in README.md

## Phase 7: Afronding

- [X] T025 Spec Kit-artefacten (plan, research, data-model, contracts, quickstart, tasks) in specs/003-volledige-cursus-hosting/
- [X] T026 Volledige eindrun: ruff, Django, JS, CSS-build, Playwright
- [X] T027 Tijdelijke testmappen en Docker-testresources opruimen

## Afhankelijkheden

Phase 2 vóór 3–5; US1 vóór US2/US3 (gedeelde route); US4 onafhankelijk van inhoud. T026 na alle
codewijzigingen.
