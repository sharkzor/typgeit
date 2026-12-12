# Research: Voortgang wissen

- **Besluit: echt verwijderen.** Een "reset-moment" zou elke afgeleide query (`_step_states`,
  `_best_stars`, `_tempo_snapshot`, tellers) moeten filteren en laat gegevens staan.
  Verwijderen houdt alles correct met nul extra logica.
- **Staat is volledig afgeleid.** Gecontroleerd in `views.py`: `_step_states`, `_route_state`,
  `_blocking_step`, `_best_stars`, `_practice_counts` en `_tempo_snapshot` lezen per request
  uit `Attempt`/`RouteAdvance`. `Attempt.tempo_reference_wpm` is een getal op de poging zelf
  (verdwijnt mee). Geen sessie-, cache- of aparte opslag, dus geen verouderde staat.
- **Module-afbakening.** Route: `MODULES[n].steps` (module 1 gebruikt `start-M-N`, de rest
  `m{M}-{moment}-{pos}`) plus `REPEATS_BY_MODULE[n]` (`herhaal-{n}-{k}`). Lange teksten
  (`lang-N`) en de zes oude proefoefeningen horen bij geen module. Keuzes bestaan alleen voor
  routestappen. Slugs komen uit `route.py`, niet uit een patroon, zodat ze niet kunnen afdrijven.
- **Bevestiging.** Aparte GET-pagina met aantallen en een POST-knop, naar het voorbeeld van
  `delete_account`, maar zonder wachtwoord omdat het account blijft (spec Assumptions).
- **Terug na succes.** Redirect naar `home`: daar zijn route, "0 van 136" en het bericht direct
  zichtbaar.
- **Gast.** De tabstatus staat in `sessionStorage` (`typgeit:begeleiding:v1`). `clear()` wist
  die sleutel en het geheugen; bij geblokkeerde opslag is er niets te wissen en dat wordt
  gezegd. Een bfcache-herstelde pagina herlaadt, anders blijven oude sterren zichtbaar.
- **Geen migratie.** Alleen `DELETE` op bestaande tabellen.
