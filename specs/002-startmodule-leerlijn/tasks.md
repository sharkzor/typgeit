# Tasks: Leerlijn en eerste startmodule

**Input**: [spec.md](spec.md), [plan.md](plan.md), [data-model.md](data-model.md), [curriculum.md](curriculum.md), [research.md](research.md), [contracts/oefenroutes.md](contracts/oefenroutes.md)
Taken worden pas `[X]` afgevinkt met uitgevoerde controle. Echte kindparticipatie en Docker-uitrol zijn bewust geen taken.

## Phase 1: Basis

- [X] T001 Modulegegevens (24 stappen, vingermap, voortgangsberekening, `lookup`) in apps/course/curriculum.py
- [X] T002 Tests voor inhoudsinvarianten in apps/course/tests/test_curriculum.py

## Phase 2: US1 Begrijpen en beginnen (P1)

- [X] T003 [US1] Home: startmodule als hoofdroute, momentenoverzicht, roadmap-notitie, losse proeven apart in templates/course/home.html en apps/course/views.py
- [X] T004 [US1] Toetsenbordfragment met tekstlabels en vingeruitleg in templates/course/_keyboard_fragment.html en templates/course/exercise.html
- [X] T005 [US1] Stijlen in de bestaande pastelstijl in static_src/input.css

## Phase 3: US2 Herhalen zonder haast (P1)

- [X] T006 [US2] Optionele vingerhulp tijdens oefenen in static/js/exercise.js en templates/course/exercise.html
- [X] T007 [US2] Einde van moment: "Klaar voor nu", vrijwillig verder/herhalen, spreidingsuitnodiging in templates/course/exercise.html
- [X] T008 [US2] Browsertests: moment 1 doorlopen, lage score kan verder, vingerhulp met toetsenbord in tests/e2e/typgeit.spec.js

## Phase 4: US3 Een volgende keer verder (P2)

- [X] T009 [US3] Voortgang/vervolgstap/warming-upalternatief in home en voortgangspagina in apps/course/views.py en templates/course/progress.html
- [X] T010 [US3] Voortgangstests (isolatie, herhaling, buiten volgorde, volledig, gast, geen scorepoort) in apps/course/tests/test_curriculum.py
- [X] T011 [US3] Browsertest: bewaren, opnieuw bezoeken, laatste opdracht alleen is niet "geoefend" in tests/e2e/typgeit.spec.js

## Phase 5: US4 Gebruiksproef voorbereiden (P3)

- [X] T012 [US4] Observatiehandleiding in specs/002-startmodule-leerlijn/observatiehandleiding.md

## Phase 6: Afronding

- [X] T013 Bestaande tests aanpassen alleen voor bewuste UI-wijziging in apps/course/tests/test_app.py
- [X] T014 README bijwerken in README.md
- [X] T015 Ruff, Django-tests, JS-tests, CSS-build, Playwright draaien en screenshots (desktop/mobiel) inspecteren

## Afhankelijkheden

T001 → T002, T003, T004, T006, T009. T003/T004 → T005. T009 → T010, T011. T015 laatst.
