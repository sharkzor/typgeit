# Research: Eindopdracht en diploma

Alle onbekenden uit de Technical Context zijn hier beslist; er staan geen openstaande vragen.

## Toegestane tekens
- **Decision**: toegestaan = `route.ALL_ROUTE_KEYS` (spatie, kleine letters, hoofdletters A–Z,
  cijfers 0–9, `.` `,` `?` `!`). Hoofdletters zijn aangeleerd met Shift; cijfers en leestekens
  komen als eigen toetsen in de route (gecontroleerd tegen de route-data).
- **Rationale**: dit is de enige bron van waarheid voor "aangeleerd". Teksten vermijden accenten,
  apostroffen, aanhalingstekens en koppeltekens (niet aangeleerd).
- **Alternatives**: eigen lijst in de contentmodule (kan uit de pas lopen) — verworpen.

## Nieuw en ongeoefend
- **Decision**: test op gedeelde substrings van 25 tekens tussen elke examentekst en alle routestappen,
  herhaalteksten, lange teksten en proefoefeningen (case-sensitive).
- **Rationale**: voorkomt onthouden van een bekende tekst; goedkoop, geautomatiseerd (SC-006).

## Modelleren van het examen
- **Decision**: eigen dataclass `Exam(Exercise)` met slug `eind-1`..`eind-6`, buiten `PRACTICE`.
- **Rationale**: Practice-lijsten (hub, herhaalplek, tempo-referentie `lang-N`) blijven onaangeroerd.
  `lookup()` kent de slug zodat `save_result` en de typpagina hergebruikt worden.
- **Alternatives**: `Practice(kind="exam")` — zou de herhaalplek, `_practice_counts` en
  tempoverwijzingen raken.

## Ontgrendelen en rotatie
- **Decision**: ontgrendeld = bevestigd account én `route_progress(...)["all_done"]` (bestaande staatafleiding,
  dus ook met oude, bewust-verder en gehaalde stappen). Server kiest de tekst op `/eindopdracht/`:
  volgende index na de laatste eindopdrachtpoging (op `id`), eerste keer `user.pk % 6`.
  Een directe GET op `/oefening/eind-N/` voor een gebruiker die niet kan starten toont uitleg (zelfde
  vergrendelpagina), dus geen start. Een ontgrendelde gebruiker mag een specifieke slug openen
  (nodig voor "Nog een keer" zonder omweg is niet nodig: de knop gaat naar `/eindopdracht/`).
- **Rationale**: deterministisch en testbaar; geen random → geen dubbele tekst.

## Pauze en beoordeling
- **Decision**: de browser stuurt `paused: bool` (alleen op eindopdrachtslugs; elders 400). Elke pauze
  (knop, Esc, blur, tabwissel) zet de vlag tot "opnieuw beginnen". Server: `exam_outcome()` =
  `goal_met` ∧ `tempo_met(…, 20)` ∧ ¬paused ∧ `correct == len(tekst)` (al verplicht).
  Een verzoek zonder `paused` op een examenslug is 400 (strikt veld, geen stilzwijgende `false`).
- **Rationale**: de server kan geen pauze zien; een gemanipuleerde client kan `paused:false` sturen — de
  actieve tijd is ook client-gemeten. Dit is een beloning, geen beveiligd certificaat; bekende grens.

## Diploma
- **Decision**: afgeleid uit eindopdrachtpogingen (oudste geslaagde = diploma; beste geslaagde optioneel).
  Wissen/ontgrendelen volgt vanzelf uit queries. Naam: invoerveld op de pagina, `textContent` in het
  diploma, geen netwerk, geen opslag, maximaal 60 tekens, witruimte samengevouwen.
- **Printen**: `@media print` verbergt kop, voet, knoppen, invoer en melding; `@page { size: A4 portrait; margin: 12mm }`;
  diploma `break-inside: avoid`, vaste hoogtes vermeden.

## Tempo weergeven
- **Decision**: resultaten tonen tempo op één decimaal naar beneden (zelfde regel als JS `tempoTenths`),
  zodat "19,9" nooit als "20" verschijnt.
