# Contract: opslaan, begeleiding en tempo

## POST `/oefening/<slug>/resultaat/` (CSRF, ingelogd + bevestigd e-mailadres)

Body (exact deze velden, ≤1024 bytes):
`{"active_ms": int 1..3600000, "correct": int == tekstlengte, "errors": int 0..2000, "attempt_id": uuid-string, "reference_id": int|null (optioneel, alleen lange teksten)}`

`reference_id` is de id van de eigen kwalificerende poging op dezelfde tekst die bij start van de run werd getoond (null = startpunt). De server leidt het tempo zelf af en bewaart het op de nieuwe poging (`tempo_reference_wpm`); een ongeldige verwijzing geeft 400. Het antwoord bevat `tempo_reference` (de nieuwste referentie voor de volgende run). Gasten krijgen in de stapconfig `earlierSteps` (alleen tips, geen slot).

| Status | Betekenis |
|---|---|
| 201 | Nieuwe poging opgeslagen |
| 200 | Zelfde `attempt_id` al bekend (`duplicate: true`); geen nieuwe rij, vaste poginguitkomst en actuele begeleidingsstaat |
| 400 | Ongeldige velden/waarden (ook ontbrekend of ongeldig `attempt_id`) |
| 403 | Niet ingelogd/onbevestigd, of CSRF-fout |
| 404 | Onbekende oefening |
| 409 | `attempt_id` bestaat al met andere stap of andere tellers |

Antwoord: `{"saved": true, "duplicate": bool, "goal_met": bool, "guidance": {...}|null, "tempo": {...}|null, "tempo_reference": {"id": int, "wpm": int}|null}`

- `guidance` (alleen routestappen): `{"state": "none|retry|choice|met|advanced|legacy", "lows": n, "seq": n, "forward": bool}`
  `seq` = aantal pogingen + keuze voor deze stap; de client negeert een lagere `seq`.
- `tempo` (alleen `lang-N`): `{"wpm": n|null, "qualifies": bool, "reason": null|"accuracy"|"short"|"time", "previous_wpm": n|null, "target_wpm": n|null, "met": bool|null}`

## POST `/oefening/<slug>/verder/` (CSRF, ingelogd + bevestigd)

Alleen routestappen. Staat `choice` → keuze vastgelegd (200, `guidance` bijgewerkt, idempotent).
Staat `met`/`advanced`/`legacy` → 200 zonder wijziging. Staat `retry`/`none` → 409
(tweede poging nog nodig). Geen body nodig.

## GET `/oefening/<route-slug>/`

Ingelogde gebruiker met openstaande herkansing (`retry`/`choice`) bij een eerdere stap: 302 naar die
stap met melding. Eerdere stappen, dezelfde stap, herhaalteksten en samples zijn nooit geblokkeerd.
De pagina bevat de begeleidingsstaat en (finals) de tempo-referentie vóór de poging.

## Gast / niet-bevestigd

Geen POST naar de server. De browser beoordeelt met dezelfde drempels en bewaart alleen in
`sessionStorage` van de tab. Niet beschikbaar → expliciete melding, begeleiding alleen op deze pagina.
