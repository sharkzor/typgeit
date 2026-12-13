# Data model

## Wijziging: `Attempt.paused`

| Veld | Type | Betekenis |
|------|------|-----------|
| `paused` | `BooleanField(default=False)` | Er was minstens één pauze in deze poging. Wordt alleen door eindopdrachtpogingen op `True` gezet; bestaande rijen blijven `False`. |

Migratie `0004_attempt_paused`: `AddField` met default; geen datamigratie, bestaande rijen blijven intact.

## Eindopdrachttekst (code, geen tabel)

`Exam(Exercise)`: `slug` (`eind-1`..`eind-6`), `title`, `goal`, `explanation`, `text` (250–350 tekens), `tip`, `number`.
Bron: `apps/course/content_exam.py`.

## Afgeleide begrippen (geen opslag)

- **Eindopdrachtpoging**: `Attempt` met `exercise_slug in EXAM_BY_SLUG`.
- **Uitkomst** (`guidance.exam_outcome`): `accuracy_met` = `goal_met(correct, errors)`; `speed_met` = `tempo_met(correct, active_ms, 20)`;
  `paused`; `passed` = beide ∧ ¬paused ∧ `correct == target_length`.
- **Diploma**: oudste geslaagde eindopdrachtpoging (datum, nauwkeurigheid, tempo); `best` = geslaagde poging met hoogste tempo (dan nauwkeurigheid).
- **Ontgrendeld**: bevestigd account ∧ `route_progress.all_done`.

## Levenscyclus

Totale reset en accountverwijdering verwijderen alle `Attempt`-rijen (dus het diploma). Modulereset filtert op routestap- en `herhaal-`-slugs en raakt `eind-*` niet.
