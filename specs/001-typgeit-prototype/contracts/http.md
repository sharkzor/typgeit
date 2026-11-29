# HTTP-contract

| Pad | Methode | Toegang | Gedrag |
|-----|---------|---------|--------|
| `/` | GET | iedereen | Welkom en oefeningenlijst |
| `/oefening/<slug>/` | GET | iedereen | Oefenscherm; 404 bij onbekende slug |
| `/oefening/<slug>/resultaat/` | POST JSON | ingelogd + geverifieerd | `{active_ms, correct, errors}` → 201 `{saved:true}`; 400 bij ongeldig; 403 anoniem/onbevestigd; 405 overig. CSRF verplicht. |
| `/voortgang/` | GET | ingelogd | Alleen eigen pogingen |
| `/privacy/` | GET | iedereen | Prototype- en gegevensinformatie |
| `/account/verwijderen/` | GET/POST | ingelogd | Bevestiging; POST verwijdert gebruiker + pogingen |
| `/accounts/...` | | | allauth: signup, login, logout, bevestiging, wachtwoordherstel |
| `/healthz` | GET | iedereen | `ok` + DB-controle |
