# Contract: oefenroutes voor de startmodule

Er komen geen nieuwe routes. De bestaande routes in `apps/course/urls.py` gelden ook voor
de 24 modulestappen met slug `start-<moment>-<positie>` (moment 1-6, positie 1-4).
Oude slugs van de losse proefoefeningen blijven ongewijzigd geldig.

## GET `/oefening/<slug>/`

- Open voor gasten en ingelogde gebruikers.
- Onbekende slug: 404. `lookup()` zoekt eerst in de modulestappen, dan in de losse oefeningen.
- Modulestap: de context bevat extra moment, positie, vingerhulp en volgende stap.
- Afrondingsflow (alleen modulestappen): bij positie 1-3 is de volgende opdracht van
  hetzelfde moment de vervolgkeuze. Bij positie 4 is "Klaar voor nu" de primaire keuze en
  zijn verder naar het volgende moment en herhalen vrijwillig. Na de laatste stap van het
  laatste moment is er geen volgende stap. Losse proefoefeningen houden hun eigen
  volgende-oefening-gedrag.

## POST `/oefening/<slug>/resultaat/`

- Alleen POST (anders 405). CSRF-beveiligd.
- Onbekende slug: 404, `{"saved": false, "error": ...}`.
- Niet ingelogd of zonder bevestigd e-mailadres: 403, niets bewaard. Gasten oefenen zonder opslag.
- Body: JSON-object met precies `active_ms`, `correct`, `errors`, alle drie gehele getallen
  (geen booleans), maximaal 1024 bytes.
- Validatie (anders 400, niets bewaard): `1 <= active_ms <= 3 600 000`;
  `correct == len(tekst)` (alleen afgeronde oefeningen); `0 <= errors <= 2000`.
- Succes: 201, `{"saved": true}`; er wordt een `Attempt` aangemaakt met `exercise_slug`
  gelijk aan de slug en `target_length = len(tekst)`.
- Geen schemawijziging; voortgang van de module is afgeleid uit bestaande `Attempt`-rijen
  (aantal verschillende modulestappen met minstens een bewaarde poging).

## Niet gewijzigd

`/voortgang/` (alleen ingelogd; toont ook modulestappen als "Moment M - titel"),
`/account/verwijderen/` (verwijdert alle pogingen via cascade), `/privacy/`, `/healthz`.
