# Implementation Plan: Tempo oefenen en sterren op de route

**Spec**: [spec.md](spec.md) · **Evidence**: [evidence.md](evidence.md)

## Summary

Routestappen zonder nieuwe toetsen (116 van 136) vragen in dezelfde nieuwe poging
90% goede toetsen én het voorlopige tempo van de module (5/8/10/12/15/20 WPM,
ongerond). Introductiestappen (20) houden de begrensde 004-regel. Elke oefenkaart
toont de beste sterren van één echte poging. "Opnieuw proberen" is de eerste actie
na een gemist doel.

## Technical Context

Python/Django 6.1, SQLite, vanilla JS-modules, Tailwind-build, Node test runner,
Playwright. Geen nieuwe afhankelijkheden, geen migratie (`goal_version` 2 past in
de bestaande smallint).

## Design

- **Beleid** (`guidance.py`): `GOAL_VERSION_ACCURACY=1`, `GOAL_VERSION=2`,
  `ROUTE_TEMPO_GOALS`, `tempo_met` (`correct*12000 >= goal*active_ms`),
  `attempt_goal`. `step_state(rows, advanced, tempo_goal)`: bij een tempostap is de
  voorrang: gecombineerd gehaald (v2) → `met`; v1 nauwkeurig → `legacy`; bewust
  verder → `advanced`; v0 → `legacy`; lage pogingen → `retry`; anders `none`. Nooit
  `choice`.
- **Stapherkenning** (`route.tempo_goal`): leeg `new_keys` ⇒ doel van de module.
- **Server** (`views.py`): `_step_states` leest `active_ms`; save-antwoord bevat
  `goal` met aparte nauwkeurigheid/tempo-status; `advance_step` weigert (409) bij
  nog niet vrijgegeven tempostappen (reeds verkregen toegang blijft idempotent);
  `_blocking_step` blijft de serverpoort voor directe URL's.
- **Beste sterren**: `_best_stars` één query over `(slug, correct, errors)`;
  per echte poging `stars_for_accuracy(accuracy_percent)`, maximum per oefening.
- **Gasten** (`guidance.js`, zelfde sleutel `typgeit:begeleiding:v1`): items krijgen
  `v:2`, `released`, `stars`; oude items worden bij lezen expliciet vertaald.
  Gedragspoort alleen in het tabblad (geen beveiliging).
- **UI**: resultaat toont nauwkeurigheid en tempo apart (tekstmarkering, geen
  aftelling); DOM-volgorde en visuele volgorde van acties zijn gelijk
  (`again-group` eerst bij open doel). `_best.html` hergebruikt `_stars.html` en
  `_trophy.html`, met zichtbare tekst en decoratieve iconen.

## Constitution / risks

Alleen tellers opgeslagen, geen tekst. De ladder is een redactionele keuze en geen
leeftijdsnorm. Bekend risico: een kind dat het tempo niet haalt blijft op de stap;
stoppen en vrij oefenen blijven altijd mogelijk.
