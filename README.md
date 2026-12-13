# typgeit

Een Nederlandstalig typeoefenprototype met geitenthema, gericht op kinderen van 8–10 jaar
(registratie heeft geen leeftijdsgrens).

> **Dit is een prototype.** Een functioneel complete QWERTY-oefenroute (6 modules, 34 oefenmomenten,
> 136 korte opdrachten) met herhaaloefeningen en lange teksten, plus zes losse proefoefeningen. De
> inhoud is niet didactisch gevalideerd en niet getoetst met kinderen; er is geen AVI-indeling,
> diploma of leerclaim. De onderzoeksbeslissing in `.specify/assessments/typcursus/decision.md` is niet
> gewijzigd. Gebruik het niet publiek met kinderen zolang privacybeleid en validatie ontbreken. Een
> bevestigd e-mailadres is **geen** ouderlijke toestemming.

## Wat zit erin

- **Beginpagina en uitleg**: gasten zien een korte welkomstintro; wie is aangemeld krijgt direct een
  compacte oefenroute (voortgang, "Ga verder" en de modules). De uitleg over route, doelen, sterren
  en account staat op `/uitleg/` (menu: Uitleg).

- **Oefenroute (QWERTY)** in 6 inklapbare modules; elk oefenmoment heeft 4 opdrachten
  (opwarmer, uitleg/herhaling, mix, toepassing). Nieuwe toetsen komen met telkens één klein
  oefenmoment; elke opwarmer gebruikt alleen toetsen die al geleerd zijn.

  | Module | Inhoud | Momenten | Opdrachten |
  |---|---|---|---|
  | 1 Thuis bij de toetsen | f j spatie, d k, s l, e i | 6 | 24 |
  | 2 Meer thuisrij | a, g h | 4 | 16 |
  | 3 Bovenrij links/rechts | r u, t y | 5 | 20 |
  | 4 Bovenrij buiten | o p, w q | 5 | 20 |
  | 5 Onderrij | v m, b n, c x z | 7 | 28 |
  | 6 Hoofdletters, leestekens, cijfers | Shift, punt/komma, ? !, 0–9 | 7 | 28 |

  Schematisch toetsenbord met vingerkleuren (optioneel, ook met toetsenbord te bedienen).
  Toetsen en vingerverdeling zijn voor **QWERTY**; er is geen ondersteuning voor andere indelingen.
  Gedrukte leestekens kunnen per variant (US, US-international, UK) afwijken; de uitleg noemt dat.
  Inhoud: `apps/course/content_route.py`, `curriculum.py` (module 1), `keyboard.py`.
- **Herhalen** (`/herhalen/`): 18 herhaalteksten (3 per module, cumulatieve toetsen) en 6 langere
  Nederlandse teksten (ruim 300 tekens, grappige onderwerpen). Onbeperkt herhaalbaar; geen kalender,
  streak of minimumtempo. Herhaalpogingen tellen **niet** mee voor de route en blokkeren niets.
  Inhoud:
  `apps/course/content_repeat.py`. Woordenlijst voor de inhoudscontrole: `lexicon.py`
  (handmatig gelezen, geen bewijs van semantische kwaliteit).
- **Eindopdracht en diploma** (`/eindopdracht/`, `/diploma/`; `specs/007-eindopdracht-diploma/`): na de
  hele route (bevestigd account) typt het kind een nieuwe tekst uit zes (250–350 tekens, alleen
  aangeleerde tekens, nergens anders gebruikt; `content_exam.py`). De **server** beoordeelt: minstens 90%
  goede toetsen én minstens 20 woorden per minuut (beide ongerond), hele tekst, **zonder pauze**.
  Elke pauze (knop, Esc, wegklikken, tabwissel) maakt er een oefenpoging van; de browser meldt dat met
  `paused` en de server bewaart alleen die boolean (`Attempt.paused`). Elke poging krijgt een andere
  tekst dan de vorige. Het diploma is afgeleid van de **eerste** geslaagde poging (geen eigen tabel):
  "Alles wissen" verwijdert het, een modulereset niet. De naam typ je op de diplomapagina en blijft in
  het scherm (niet verstuurd, niet bewaard); printen gaat via de browser op één A4. Het is een
  beloning van de typgeit, geen officieel certificaat, en de norm is een voorlopige eigen keuze. De
  tijd wordt in de browser gemeten, dus dit is geen beveiligd examen.
- **Voortgang**: "x van 136 geoefend" (en per module) telt unieke routestappen uit bewaarde
  resultaten van ingelogde, bevestigde gebruikers. Duplicaten, losse proefoefeningen en herhaalteksten
  vullen de teller niet. Gasten worden niet gevolgd op de server. Geoefend betekent niet beheerst
  en ook niet "doel gehaald" (zie hieronder). Module 1 blijft "x van 24".
- **Begeleide voortgang** (basis uit `specs/004-begeleide-voortgang`, hieronder aangescherpt door
  005 voor opdrachten zonder nieuwe toetsen; vervangt de eerdere "nooit een
  poort"-regel voor routestappen): een routestap haalt het **voorlopige** oefendoel bij minstens
  **90% goede toetsen, ongerond** (89,5% haalt het niet; de sterren blijven op afgeronde
  nauwkeurigheid). De 90% is een redactionele keuze, geen wetenschappelijk bewezen norm. Een eerste
  lage poging vraagt **één** volledige herkansing; na een tweede lage poging kiest het kind zelf
  "Toch verder, later oefenen". Die keuze telt als *nog oefenen*, niet als gehaald; een latere
  geslaagde herhaling verandert dat. Voor een ingelogd kind staat een open herkansing ook bij directe
  URL's naar latere route-stappen in de weg (de server stuurt terug naar de stap); herhaalplek,
  eindteksten, de stap zelf en overzichtspagina's blijven open en nooit-bezochte modules zijn niet
  vergrendeld. Eerdere pogingen zonder doelstatus (`goal_version` 0) tellen als *geoefend* en
  blokkeren nooit. Home en Mijn voortgang tonen geoefend, doel gehaald en nog oefenen met links.
  Gasten krijgen hetzelfde gedrag per tabblad via `sessionStorage` (alleen aantallen, geen tekst;
  bij geblokkeerde opslag meldt de pagina dat); dit is didactische begeleiding, geen beveiliging.
  Elke afgeronde poging krijgt een willekeurig `attempt_id`; opnieuw opslaan van dezelfde poging
  maakt geen tweede poging.
- **Tempo en beste sterren** (spec `specs/005-tempo-en-sterren`): van de 136 routestappen hebben
  **116** geen nieuwe toetsen; die vragen in dezelfde nieuwe poging **90% goede toetsen én een
  voorlopig tempo** (module 1 t/m 6: 5, 8, 10, 12, 15 en 20 woorden per minuut, gestandaardiseerd
  5 tekens = 1 woord, **ongerond** vergeleken: 4,99 haalt 5 niet). Er is geen tweede-poging-uitweg en geen
  "toch verder" bij zo'n stap; stoppen, pauzeren en vrij oefenen blijven altijd kunnen. De overige
  **20** introductiestappen (met nieuwe toetsen) houden de begrensde regel van 004. Het tempo is een
  redactionele keuze en geen leeftijdsnorm. Het resultaat toont eerst nauwkeurigheid en daarna tempo,
  elk met eigen status en zonder aftelling; "Opnieuw proberen" staat als eerste actie na een gemiste
  stap, ook in de leesvolgorde. Eerdere toegang blijft: `goal_version` 0 en 004-pogingen met een
  nauwkeurigheidsdoel of bewuste keuze blijven toegang geven zonder het gecombineerde doel te claimen;
  lage 004-pogingen zonder keuze blijven *nog oefenen*. Vrij oefenen (herhaalteksten, eindteksten,
  proefoefeningen) wordt nooit geblokkeerd en telt niet als route. Het lange-tekstfilter
  (150 tekens, 20 seconden) geldt alleen voor het persoonlijk tempo, niet voor korte routestappen.
  Elke oefenkaart toont de **beste sterren** van één echte poging (route 136, proefoefeningen 6,
  herhaalteksten 18, eindteksten 6), of "Nog niet geoefend"; een latere lagere poging verlaagt dat
  nooit. Voor accounts is dit het beste ooit, voor gasten het beste in dit tabblad vanaf nu
  (`sessionStorage`, alleen een getal, geen tekst; oude gastgegevens zonder sterren tonen er geen).
  Sterren blijven nauwkeurigheid-alleen en staan los van het doelstatuslabel. Dit vereist geen
  migratie: `goal_version` 2 past in de bestaande kolom.
- **Persoonlijk tempo** (alleen de zes lange teksten, los van sterren en poorten): tekens/5 per
  actieve minuut op hele getallen afgerond, alleen voor pogingen met minstens 90% goede toetsen,
  150 tekens en 20 seconden actieve tijd. De eerste geschikte poging is het startpunt; daarna is de
  uitnodiging "vorig tempo + 1" op dezelfde tekst. Gasten zien alleen het gemeten tempo.
- De zes oorspronkelijke proefoefeningen blijven apart bereikbaar (zelfde URL's en resultaten).
- Oefenen zonder account (alleen tijdelijke herkansingshulp in het tabblad), met directe toetsfeedback, foutcorrectie
  (foute toets blijft op dezelfde plek staan), pauze (`Esc`/knop/tabwissel; pauzetijd telt niet mee),
  opnieuw proberen en een rustig resultaat (nauwkeurigheid, oefentijd, geen diploma).
- Account met e-mail + wachtwoord (django-allauth), verplichte e-mailverificatie, wachtwoordherstel,
  eigen voortgang, accountverwijdering inclusief resultaten.
- Voortgang wissen en opnieuw beginnen (Mijn voortgang): alles of één module, met een aparte
  bevestigingspagina met aantallen; het account blijft. Echt verwijderen en niet ongedaan te maken
  (maak eerst een back-up met `deploy/backup.sh` als je zekerheid wilt). Een module is de
  routestappen plus de herhaalteksten van die module; losse proefoefeningen en lange teksten gaan
  alleen bij "Alles wissen" mee. Gasten kunnen op de uitlegpagina de tabstatus wissen. Geen migratie.
- Alleen tellers worden opgeslagen (tijd, juiste/foute toetsen); nooit getypte tekst.
- SQLite, gunicorn + WhiteNoise, niet-root container, setupscript, back-upcommando.

Na een oefening staan **1–5 sterren** centraal; bij vijf sterren krijg je een beker.
Afmaken levert één ster op. Vanaf 60%, 75%, 85% en 95% nauwkeurigheid (afgerond op
hele procenten) komt er telkens een bij. Snelheid en pauzes beïnvloeden de sterren
niet. De cijfers staan achter een uitklapknop; bewaarde resultaten tonen dezelfde
sterren in Mijn voortgang. De beloning is geen oordeel over typevaardigheid.

De vormgeving gebruikt een eigen vriendelijke geitenillustratie, zachte kleuren,
ruime kaarten en rustige gelaagdheid, geïnspireerd op
[Apple HIG](https://developer.apple.com/design/human-interface-guidelines/materials)
en [Microsoft Fluent](https://fluent2.microsoft.design/design-principles).
Geen externe lettertypen, beeldbestanden of trackers nodig.

Stack (versies gecontroleerd op 2026-11-28 via PyPI/npm/Docker Hub, vastgepind):
Python ≥3.12 (container 3.15.2, lokaal getest op 3.15.0), Django 6.1.3, django-allauth 65.23.0,
gunicorn 27.0.1, whitenoise 6.12.0, Tailwind CSS 4.3.5, Playwright 1.65.1, ruff 0.17.6.
Draaiende SQLite-runtime: `manage.py typgeit_check` toont de werkelijk gebruikte versie
(lokaal 3.54.1; in de container hangt dat af van de Python-image).

## Lokaal ontwikkelen

```sh
uv sync                         # Python-dependencies (.venv)
npm ci && npm run build:css     # Tailwind-CSS naar static/css/app.css
export TYPGEIT_DEBUG=1          # ontwikkelmodus: mail gaat naar de console
uv run manage.py migrate
uv run manage.py runserver      # alleen ontwikkeling
```

Bevestigingsmails verschijnen in de terminal van `runserver`. De database staat in `data/`.

## Tests

```sh
export TYPGEIT_DEBUG=1
uv run ruff check . && uv run ruff format --check .
uv run manage.py test                 # Django: accounts, mail, isolatie, validatie, verwijderen
npm run test:js                       # typlogica (node:test)
npx playwright install chromium       # eenmalig
npm run test:e2e                      # browserflows (eigen server, eigen database data/e2e)
```

## Container en deployen (Ubuntu, achter je eigen reverse proxy)

Vereist: Docker Engine + Compose plugin ≥ 2.30 (het script installeert niets en gebruikt geen sudo).
Er zit **geen** nginx of Nginx Proxy Manager (NPM) in dit project: je bestaande NPM regelt
certificaat en publieke poort 443.

```sh
deploy/setup.sh                 # vraagt URL, poort, bind-adres, afzender en SMTP
deploy/setup.sh --check         # opnieuw alles controleren zonder te starten
deploy/setup.sh --check --smtp-connect          # ook SMTP-login testen (geen mail)
deploy/setup.sh --check --test-mail ADRES       # bewust één testmail sturen
deploy/setup.sh --reconfigure --url https://typgeit.example.nl --port 8063 --bind 127.0.0.1
deploy/compose.sh up -d --build # start (gebruik altijd compose.sh, niet kaal docker compose)
```

Twee bestanden, nooit als shell ingelezen en nooit in git of image:

- `deploy/typgeit.env` (modus 600): geheimen en app-instellingen (secret key, hosts, CSRF-origins,
  SMTP). Wordt alleen als `env_file` van de container gebruikt.
- `deploy/compose.env`: niet-geheime waarden `TYPGEIT_BIND`, `TYPGEIT_PORT` (standaard **8063**),
  `TYPGEIT_PROXY_NETWORK`. Compose vult `ports:` niet vanuit `env_file`; `deploy/compose.sh` geeft dit
  bestand daarom expliciet mee met `--env-file`. De container luistert intern altijd op 8000.
- Setup valideert URL (https, volledig domein, zonder pad), poort 1–65535, bind-adres (IPv4) en
  netwerknaam en weigert ongeldige invoer. Een bestaande geheime sleutel/config blijft staan tenzij je
  `--reconfigure` of "j" kiest (dan eerst `.bak-<tijd>`; de secret key blijft behouden). Eerdere
  installaties met poort 8000 krijgen een melding dat de standaard nu 8063 is.
- Voorbeelden: `deploy/env.example` en `deploy/compose.env.example` (alleen placeholders).
  `.gitignore`/`.dockerignore` sluiten `typgeit.env*`, `compose.env*`, `*.bak-*`, `*.tmp`, `*.new`,
  sleutelbestanden en `backups/` uit.
- **Ziggo-SMTP**: host `smtp.ziggo.nl`, poort `587`, STARTTLS, volledig e-mailadres + e-mailwachtwoord.
  Zonder geldige SMTP-instellingen mislukt registreren met een foutpagina (503) en wordt geen account
  aangemaakt. Aflevering is niet getest.

### Nginx Proxy Manager koppelen

NPM (zie [de officiële gids](https://nginxproxymanager.com/guide/)) stuurt standaard `Host` en
`X-Forwarded-Proto` door; voeg **geen** eigen headers toe. In NPM: *Proxy Host* → Domain Names = je
domein, Scheme `http`, Forward Hostname/Port zoals hieronder; tab SSL: certificaat + **Force SSL**.
Zonder `X-Forwarded-Proto: https` volgt een redirectlus; daarom vertrouwt de app die header
(`SECURE_PROXY_SSL_HEADER`), dus **bereik de app nooit rechtstreeks vanaf het internet**: forward
op je router alleen 80/443 naar NPM, nooit 8063. `TYPGEIT_USE_X_FORWARDED_HOST` blijft `false`.

| Situatie | `--bind` | NPM Forward Hostname → Port |
|---|---|---|
| NPM draait op dezelfde host, niet in Docker | `127.0.0.1` | `127.0.0.1` → `8063` |
| NPM draait op een andere LAN-host | LAN-IP van deze host | dat LAN-IP → `8063` (firewall: alleen NPM-host) |
| NPM draait in Docker op dezelfde host | `--proxy-network <naam>` (extern netwerk van NPM) | `typgeit` → `8000` |

**Let op:** wijs een NPM-container nooit naar `127.0.0.1`; dat is de NPM-container zelf. Voor het
gedeelde netwerk gebruikt `deploy/compose.sh` automatisch `docker-compose.proxy-network.yml` (alleen
een netwerkkoppeling, geen extra service); het netwerk moet bestaan (`docker network ls`).
`deploy/setup.sh` print na afloop de passende NPM-instellingen. Het script raakt NPM zelf niet aan.

Configuratiecontrole: `deploy/compose.sh run --rm --no-deps typgeit python manage.py typgeit_check`
(Django `check --deploy`, migratiestatus, SQLite-versie). Health: `/healthz` (zonder redirect), maar
alleen met een toegestane `Host`. Update: maak eerst een back-up (`deploy/backup.sh`, zie hieronder),
daarna `git pull && deploy/compose.sh up -d --build`; migraties (`0002_guided_progress` en
`0003_tempo_reference`, die kolommen en een tabel toevoegen en oude meetgegevens behouden) draaien bij start en het
volume `typgeit-data` blijft. Gebruik **nooit** `down -v` zonder back-up.

### Back-up en herstel (SQLite)

Kopieer het databasebestand niet terwijl de app draait; gebruik de SQLite-backup-API:

```sh
deploy/backup.sh        # schrijft ./backups/typgeit-<tijd>.sqlite3 (modus 600); kopieer buiten de host
```

Herstel (app eerst stoppen; het huidige bestand blijft als `.vorige` bewaard):

```sh
deploy/compose.sh stop typgeit
deploy/compose.sh run --rm --no-deps -T --entrypoint sh typgeit -c 'cat > /data/restore.sqlite3' < backups/<bestand>
deploy/compose.sh run --rm --no-deps --entrypoint sh typgeit -c 'cd /data && mv typgeit.sqlite3 typgeit.sqlite3.vorige; rm -f typgeit.sqlite3-wal typgeit.sqlite3-shm; mv restore.sqlite3 typgeit.sqlite3'
deploy/compose.sh up -d
```

Back-ups bevatten e-mailadressen en wachtwoordhashes. Bewaartermijnen en off-host back-upbeleid zijn
nog niet bepaald. SQLite met één gunicorn-worker past bij kleine aantallen gebruikers; er is geen
belastingtest gedaan.

## Validatie (ontwikkelmachine)

- Tempo en beste sterren (2026-12-04, lokaal): Django 103 tests, JS 21, Playwright 27, ruff,
  `makemigrations --check` schoon. De productiecontainer is op een afzonderlijk testvolume
  gecontroleerd met oude 004-gegevens: bestaande toegang behouden, open doelen niet vrijgeven,
  drie langzame pogingen zonder overslaan, dubbele opslag, exacte tempogrens, sterrenoverzicht
  en proxyheaders/statische bestanden. De thuisinstallatie is niet gewijzigd. De tempoladder
  en 90% zijn voorlopig en niet kindgevalideerd.
- Begeleide voortgang (2026-12-04): Django 92 tests, JS 17, Playwright 22 (desktop, mobiel, reduced
  motion), ruff check/format, `makemigrations --check` schoon. Ook de productiecontainer is
  gebouwd en op een afzonderlijk testvolume vanaf het oude schema bijgewerkt: behoud van
  resultaten/sterren, herkansing/keuze, dubbele opslag, proxyheaders/statische bestanden,
  herstart en consistente SQLite-back-up gecontroleerd. De thuisserver is niet bijgewerkt
  en er is geen formele kindvalidatie; de 90% en het tempo zijn voorlopige redactionele keuzes.
- Basis (2026-11-29): Django 64+ tests, JS 10, Playwright 14, ruff check/format.
- Docker (29.8.2) echt gebouwd en gedraaid met eigen project/volume op `127.0.0.1:18063`: migraties,
  `manage.py check --deploy` (geen problemen), `/healthz` 200, statische bestanden 200, met
  `Host` + `X-Forwarded-Proto: https` geen redirectlus (zonder die header 301 naar https, onbekende
  Host 400, verkeerde Origin 403), https-bevestigingslinks, herstart behoudt gebruikers, SQLite-backup
  (integrity_check ok) hersteld in een los testvolume. Er is geen echte NPM, domein, SMTP of
  thuisserver gebruikt.

## Checklist vóór publiek gebruik (operator)

Dit project levert technische hostbaarheid, geen juridische of pedagogische vrijgave. Jij beslist en
documenteert zelf: privacyverklaring en contactadres, bewaartermijnen en verwijderproces,
toestemming voor kinderen onder de wettelijke leeftijd (e-mailverificatie is dat niet), SMTP-afzender
en aflevering, off-host back-ups, firewall/poortdoorsturing (alleen NPM op 80/443), en eventuele
toetsing van de inhoud met kinderen en leerkrachten.

## Bekende beperkingen / open punten

- Niet getoetst met kinderen; teksten zijn handmatig nagelezen maar niet didactisch gevalideerd.
- Alleen QWERTY. Geen echte NPM-, DNS- of SMTP-test; Ziggo-aflevering onbekend.
- Geen belastingtest (SQLite, één worker). Geen volledige toegankelijkheidsaudit; basis:
  toetsenbordbediening, zichtbare focus, tekst naast kleur, `prefers-reduced-motion`.

Specificaties, plannen en taken: `specs/001-typgeit-prototype/`, `specs/002-startmodule-leerlijn/`,
`specs/003-volledige-cursus-hosting/`.
