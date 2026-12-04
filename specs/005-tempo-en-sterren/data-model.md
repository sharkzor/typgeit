# Data Model: Tempo en sterren

Geen schemawijziging; `makemigrations --check` blijft schoon.

## Attempt (bestaand)
- `goal_version` (smallint): 0 = vóór begeleiding, 1 = alleen nauwkeurigheidsdoel
  (004), **2 = nauwkeurigheid + tempo bij tempostappen**. Nieuwe pogingen: 2.
- `active_ms`, `correct_keystrokes`, `error_keystrokes` leveren zowel tempo als
  nauwkeurigheid; er komt geen opgeslagen tempo bij.

## Afgeleid
| Begrip | Regel |
|---|---|
| Tempostap | `Step.new_keys` leeg (116 van 136; 20 introductiestappen) |
| Tempodoel | module 1–6: 5, 8, 10, 12, 15, 20 |
| Poging haalt doel | nauwkeurigheid ≥ 90% (ongerond) én `correct*12000 ≥ doel*active_ms`, v2 |
| Stapstaat | `none`, `retry`, `choice` (alleen intro), `met`, `advanced`, `legacy` |
| Beste sterren | max over echte pogingen van `stars_for_accuracy(round-half-up accuracy)` |

## RouteAdvance (bestaand)
Bij een nog niet vrijgegeven tempostap weigert `advance_step` (409).
Bestaande rijen blijven toegang geven; een herhaalde aanvraag voor reeds verkregen
toegang geeft 200 zonder nieuwe vrijstelling.

## Gastopslag (`sessionStorage`, `typgeit:begeleiding:v1`)
Per slug: `{lows, met, advanced, released, stars, v:2}`. Items zonder `v` (004) worden
bij lezen vertaald: bij tempostappen wordt `met` → `released`; `stars` blijft onbekend.
Nooit tekst of tijden.
