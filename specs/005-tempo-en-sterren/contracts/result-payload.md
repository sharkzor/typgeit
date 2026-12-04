# Contract: opslagantwoord en overzicht

`POST /oefening/<slug>/resultaat/` (ongewijzigd verzoek: `active_ms`, `correct`,
`errors`, `attempt_id`, optioneel `reference_id`).

Antwoord voor routestappen (naast de 004-velden):

```json
{
  "goal_met": false,
  "goal": {"accuracy_met": true, "speed_met": false, "tempo_goal": 5, "met": false},
  "guidance": {"state": "retry", "forward": false, "tempo_goal": 5}
}
```

- `goal.tempo_goal` is `null` bij introductiestappen; dan is `met` = nauwkeurigheid.
- Tempo geldt alleen voor pogingen met `goal_version >= 2`.
- `POST /oefening/<slug>/verder/` geeft 409 voor nog niet vrijgegeven tempostappen;
  reeds verkregen toegang geeft idempotent 200 zonder nieuwe vrijstelling.
- Directe GET naar een latere stap blijft doorverwijzen bij `retry`/`choice` van een
  eerdere stap; herhaalplek, eindteksten en proefoefeningen worden nooit geblokkeerd.

Overzichtspagina's: elke kaart bevat `[data-best-slot="<slug>"]` met "Beste: N van 5
sterren" of "Nog niet geoefend"; gasten vullen dit uit `#best-template`.
