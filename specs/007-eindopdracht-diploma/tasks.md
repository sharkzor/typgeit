# Tasks: Eindopdracht en typgeit-diploma

**Input**: `specs/007-eindopdracht-diploma/` (plan, spec, research, data-model, contracts, quickstart)
Tests zijn gevraagd in de opdracht en staan per verhaal.

## Phase 1: Setup

- [X] T001 Nieuwe contentmodule `apps/course/content_exam.py` met zes teksten (250–350 tekens, alleen aangeleerde tekens)
- [X] T002 [P] `Exam`-dataclass, `EXAM`, `EXAM_BY_SLUG` en `lookup()` in `apps/course/route.py`

## Phase 2: Foundational

- [X] T003 `Attempt.paused` in `apps/course/models.py` en migratie `apps/course/migrations/0004_attempt_paused.py`
- [X] T004 [P] `EXAM_TEMPO_GOAL` en `exam_outcome()` (ongerond, tempo op tiende naar beneden) in `apps/course/guidance.py`
- [X] T005 `apps/course/exam.py`: `next_exam()` (rotatie), `exam_attempts()`, `outcome_of()`, `diploma()` (eerste geslaagde, beste); ontgrendelen in `views._exam_status`

## Phase 3: US1 Eindopdracht doen (P1) 🎯 MVP

- [X] T006 [US1] `views.py`: `exam_start` + route `eindopdracht/`; examenmodus in `exercise_detail`; `_parse_result` strikt `paused`; `save_result` slaat `paused` op, weigert vergrendeld (403), uitkomst in `_result_payload`
- [X] T007 [US1] `templates/course/exercise.html`: examenintro (norm, pauzeregel, geen officieel certificaat), resultaatblok `res-exam`, "Nog een poging" als link naar `/eindopdracht/`
- [X] T008 [US1] `static/js/exercise.js`: pauzevlag, `paused` in payload, examenresultaat uit serverantwoord
- [X] T009 [P] [US1] Tests `apps/course/tests/test_exam.py`: content, grenzen, paused, rotatie, idempotentie, vergrendeling, geen invloed op route/herhaalplek

## Phase 4: US2 Nog niet beschikbaar (P1)

- [X] T010 [US2] `templates/course/exam_locked.html` en weergave in `exam_start`/`exercise_detail`
- [X] T011 [P] [US2] Ingang `_exam_entry.html` op `home.html` en `progress.html`
- [X] T012 [P] [US2] Tests gating (gast/ongeverifieerd/route niet af/gemengd), directe GET, ingangen

## Phase 5: US3 Diploma (P1)

- [X] T013 [US3] `diploma` view + route, `diploma.html`, `static/js/diploma.js` (`diplomaName`), CSS + `@media print`
- [X] T014 [P] [US3] `tests/js/diploma.test.js`; Django-tests diploma

## Phase 6: US4 Wissen en samenhang (P2)

- [X] T015 [US4] Titel "Eindopdracht · …" op voortgang; `reset_progress.html` over het diploma; modulereset laat `eind-*` staan
- [X] T016 [P] [US4] Tests totale/modulereset en migratie (`paused=False`)

## Phase 7: Documentatie, e2e en verificatie

- [X] T017 [P] Uitlegpagina, `privacy.html`, `README.md`
- [X] T018 `tests/e2e/seed.py` (vier `e2e-exam-*` accounts, complete route in één query) en vier Playwright-tests
- [X] T019 Verificatie (ruff, 159 Django, 26 JS, migratiecontrole, CSS, 43 Playwright); schermafbeeldingen bekeken

## Eindcontrole

Bekeken (animaties uit): diplomascherm met naam (1280 px), diploma in printemulatie, diploma op 360 px met lange naam,
resultaat van een gepauzeerde poging, vergrendelde uitlegpagina. PDF-export in de browsertest geeft precies één pagina.
