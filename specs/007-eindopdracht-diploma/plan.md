# Implementation Plan: Eindopdracht en typgeit-diploma

**Branch**: `007-eindopdracht-diploma` | **Date**: 2026-12-13 | **Spec**: [spec.md](spec.md)
**Research**: [research.md](research.md) · **Data**: [data-model.md](data-model.md) · **Contracts**: [contracts/](contracts/) · **Quickstart**: [quickstart.md](quickstart.md)

## Summary

Na de hele route kan een bevestigd account een eindopdracht typen: een nieuwe, ongeoefende
tekst uit zes. De server beoordeelt de poging (≥90% én ≥20 woorden per minuut, ongerond,
zonder pauze, hele tekst). De eerste geslaagde poging is het diploma, dat op een printbare
pagina staat; de naam wordt alleen in de browser getypt. Hergebruik van de bestaande
typpagina (`exercise.html`, `exercise.js`) met een examenmodus; één extra booleankolom.

## Technical Context

**Language/Version**: Python 3.15 / Django 6.1, SQLite, browser-ES-modules, Tailwind (`npm run build:css`)
**Dependencies**: geen nieuwe
**Storage**: `Attempt.paused` (BooleanField, default False) + migratie `0004`; geen naam, geen diplomatabel (afgeleid)
**Testing**: Django `manage.py test`, `node --test`, Playwright
**Project Type**: server-rendered webapp met kleine JS-modules
**Constraints**: diplomapagina print op één A4; geen server-side pdf; geen tracking; gasten geen opslag
**Scale/Scope**: 6 teksten, 2 nieuwe URL's, 1 nieuwe pagina, 1 migratie

## Constitution Check

| Principe | Beoordeling |
|----------|-------------|
| I Kind centraal / geen druk | Geen aftelklok; opnieuw proberen onbeperkt; pauzeren mag en wordt vooraf uitgelegd; vriendelijke taal bij missen. |
| II/III Onderzoek, snelheid niet alleen | 90%/20 wpm is een expliciete eigen keuze van de eigenaar (gelijk aan module 6), als voorlopig gelabeld. Nauwkeurigheid blijft verplicht. |
| IV Privacy | Alleen een boolean extra; naam nergens bewaard (ook niet in localStorage); diploma verdwijnt bij totale reset en accountverwijdering (cascade). |
| V Eenvoud / tests | Afgeleid diploma, geen nieuwe tabel; tests voor elke norm en grens. Geen kindvalidatie: genoemd als beperking. |

Poort: geslaagd. Na ontwerp: geen schending (geen complexiteit te rechtvaardigen).

## Project Structure

```text
specs/007-eindopdracht-diploma/  plan, research, data-model, contracts/, quickstart, tasks
apps/course/content_exam.py      zes teksten (titel, doel, uitleg, tekst, tip)
apps/course/route.py             Exam-dataclass, EXAM, EXAM_BY_SLUG, lookup()
apps/course/guidance.py          EXAM_TEMPO_GOAL, exam_outcome()
apps/course/exam.py              unlock, tekstrotatie, diploma afleiden (geen views)
apps/course/models.py            Attempt.paused
apps/course/migrations/0004_attempt_paused.py
apps/course/views.py             exam_start, diploma, exam in exercise_detail/_parse_result/save_result/progress/home/reset
apps/course/urls.py              eindopdracht/, diploma/
static/js/exercise.js            pauzevlag, paused in payload, examenresultaat
static/js/diploma.js (+ test)    naamregel (puur) en afdrukknop
templates/course/                exam_locked.html, diploma.html, wijzigingen in exercise/home/progress/explanation/privacy/reset
static_src/input.css             diploma + @media print
tests/                           apps/course/tests/test_exam.py, tests/js/diploma.test.js, tests/e2e
```

**Structure Decision**: bestaande Django-app uitbreiden; logica (puur) in `guidance.py`, database-afleiding in `exam.py`, views dun.

## Complexity Tracking

Geen schendingen.
