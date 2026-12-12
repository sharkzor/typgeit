# Data model: Voortgang wissen

Geen schemawijziging. Bestaande entiteiten, alleen verwijderd per gebruiker:

| Entiteit | Sleutel | Wissen totaal | Wissen module N |
|---|---|---|---|
| `Attempt` | `user`, `exercise_slug` | alle van `user` | slug ∈ routestappen van N ∪ `herhaal-N-*` |
| `RouteAdvance` | `user`, `exercise_slug` | alle van `user` | slug ∈ routestappen van N |

Blijft altijd: `User`, `EmailAddress`, sessie, gegevens van andere gebruikers.
Blijft bij een module-reset ook: andere modules, losse proefoefeningen, `lang-N`.

Afgeleid (niet opgeslagen): stapstaat, tellers, beste sterren, open herkansing, tempoverwijzing.

Gast: `sessionStorage["typgeit:begeleiding:v1"]` (alleen tab); `clear()` verwijdert de sleutel.
