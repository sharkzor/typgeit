# Datamodel: 003

**Databaseschema: ongewijzigd** (geen migratie). Alleen inhoud in code; voortgang afgeleid.

## Inhoudsentiteiten (onveranderlijk, in code)

- **Module**: nummer 1–6, titel, momenten.
- **Moment**: nummer, nieuwe toetsen, 4 stappen (module 1: 6 momenten; 2–6: 4, 5, 5, 7, 7).
- **Step**: `slug`, `module`, `moment`, `position` (1 = opwarmer), `kind`, `text`, `new_keys` (alleen
  positie 2, modules ≥ 2). Totaal 136; module 1 = 24.
- **Practice**: `slug`, `kind` (`herhaal` | `lang`), `module`, `number`, `text`. 18 herhalingen
  (`herhaal-{mod}-{1..3}`) en 6 lange teksten (`lang-1..6`, 319–342 tekens).
- **Legacy Exercise**: zes proefoefeningen, ongewijzigd.
- **Toets/vinger**: `KEY_FINGERS` (QWERTY: letters, cijfers, `,` `.`; `?` `!` en hoofdletters via Shift).

## Opgeslagen

`Attempt` (bestaand): gebruiker, `exercise_slug`, tellers (juist/fout/tijd), tijdstempel.
Geen getypte tekst, geen gastgegevens.

## Afgeleide voortgang

`route_progress(slugs)` → `done`, `count`/`total` (totaal en per module), `next` (eerste niet-geoefende
stap), `all_done`, `warmup`/`review`. Alleen slugs in de routeindex tellen; duplicaten tellen één keer;
Practice- en legacy-slugs tellen niet. `all_done` vereist alle 136 stappen.

## Invarianten (getest)

Alle tekens cumulatief geïntroduceerd; opwarmers zonder latere toetsen; elke nieuwe toets keert terug;
elke toets heeft een vinger conform het toetsenbord; q/x alleen in echte woorden; alle woorden in lexicon.
