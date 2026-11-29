# Contract: routes en paginagedrag

| URL | Naam | Gedrag |
|---|---|---|
| `/` | home | Route met 6 inklapbare modules, voortgang (ingelogd), suggestie volgende stap; gasten: melding dat niets wordt bewaard |
| `/herhalen/` | practice | Hub: herhaalteksten per module en 6 lange teksten; altijd bereikbaar, zonder account |
| `/oefening/<slug>/` | exercise | Route-stap, herhaal-/langtekst of legacy-oefening; bestaande URL's en slugs blijven |
| `/voortgang/` | progress | Per module en totaal ("x van 136"), sterren en statistieken (inklapbaar) |
| `/oefening/<slug>/resultaat/` | save | Bestaand: CSRF, verificatie verplicht, tellervalidatie, max 2000 fouten/1 uur |
| `/healthz` | – | 200 `ok`; geen SSL-redirect; alleen toegestane Host |

Regels: onbekende slug → 404; Practice/legacy-pogingen vullen introductieteller niet;
alles anoniem bruikbaar; geen nieuwe gasttracking; geen getypte tekst in opslag.
