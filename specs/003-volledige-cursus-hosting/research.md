# Onderzoek en besluiten: 003

Geen nieuw assessment; de beslissing in `.specify/assessments/typcursus/decision.md` en het
onderzoek van 001/002 blijven leidend. Dit bestand legt alleen de bouwkeuzes vast.

| Besluit | Reden | Alternatief |
|---|---|---|
| Alleen QWERTY | Gekozen door de gebruiker; geen valse ondersteuning voor AZERTY/Dvorak | Meerdere indelingen: buiten scope |
| Geen nieuw schema; voortgang uit `Attempt`+slug | Bestaande resultaten (module 1) blijven geldig, minder risico | Eigen voortgangstabel: migratie en dubbele waarheid |
| Slugs `m{mod}-{moment}-{pos}`, `herhaal-{mod}-{n}`, `lang-{n}` | Stabiel, leesbaar, botst niet met `start-M-N` | Nummering over modules heen: breekt bij toevoegen |
| Herhaalpogingen tellen niet mee voor route | Voorkomt valse "geoefend"-stand | Meetellen: oefenen verandert dan de route |
| Nieuwe toets op positie 2 van een moment, opwarmer zonder nieuwe toetsen | Vereiste uit de spec | Alles in één stap: te veel tegelijk |
| Hoofdletters met Shift van andere hand | Standaard typtechniek, ook uitgelegd | Willekeurige Shift |
| Woordenlijst (`lexicon.py`) + handmatige leesronde | Automatisch bewijst alleen toetsbeperking, geen betekenis | Geen controle |
| Poort 8063 standaard, intern 8000 | Wens gebruiker; interne poort vast, dus consistent | Dynamische containerpoort |
| Geen nginx/NPM-service | Gebruiker draait NPM al | Eigen proxycontainer: dubbele proxy |
| `compose.env` via `--env-file`, `typgeit.env` als `env_file` | Compose vult `ports:` niet uit `env_file`; geheimen blijven gescheiden | Alles in één bestand: geheimen in interpolatie |
| Nooit `source` op env-bestanden | Geen uitvoerbare geheimen | `source`: code-injectie |
| `X-Forwarded-Proto` vertrouwd, `X-Forwarded-Host` niet | NPM stuurt Host en proto door; voorkomt hostspoofing | Beide vertrouwen |
| `/healthz` uitgezonderd van SSL-redirect | Gezondheidscheck zonder proto-header | Geen uitzondering: 301-lus bij checks |
| `--no-control-socket` bij gunicorn | Root-bestandssysteem is read-only; gaf foutmelding bij start | Schrijfbare map |

Bronnen: NPM-gids https://nginxproxymanager.com/guide/ (Host en `X-Forwarded-Proto` worden doorgegeven,
gecontroleerd door de hoofdagent op 2026-11-29); Django-documentatie voor `SECURE_PROXY_SSL_HEADER`.

## Beperkingen van bewijs

Er is geen didactische validatie, geen kindertest, geen echte NPM/DNS/SMTP. Docker is lokaal gebouwd en
gedraaid (zie [quickstart.md](quickstart.md)).
