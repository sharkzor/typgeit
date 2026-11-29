# Implementatieplan: Volledige QWERTY-cursus en thuishosting

**Spec**: [spec.md](spec.md) · **Leerlijn**: [curriculum.md](curriculum.md) · **Hosting**: [hosting-context.md](hosting-context.md)
**Datum**: 2026-11-29 · **Branch**: `main` (geen featurebranch nodig)

## Samenvatting

De bestaande startmodule (module 1, 24 stappen, vaste slugs `start-M-N`) wordt uitgebreid tot een
volledige QWERTY-route van zes modules met herhaalmateriaal, een schematisch toetsenbord met
vingerhulp, en een Docker-setup die achter de bestaande Nginx Proxy Manager (NPM) draait op poort
8063. Er is geen nieuw datamodel: voortgang blijft afgeleid uit `Attempt` + stabiele slugs.

## Technische context

Python 3.15 (container 3.15.2), Django 6.1.3, django-allauth 65.23.0, SQLite, gunicorn 27 + WhiteNoise,
Tailwind 4.3.5, browser-ES-modules, Playwright 1.65.1. Alle versies ongewijzigd. Geen nieuwe
afhankelijkheden. Doelplatform: Ubuntu-thuisserver, Docker Compose, NPM al aanwezig.
Geen openstaande NEEDS CLARIFICATION: QWERTY en eigenaarschap van de proxy zijn besloten.

## Constitution-check

| Principe | Beoordeling |
|---|---|
| Kind centraal, geen tijdsdruk | Geen timer, streak, scorepoort; herhalen vrijwillig; uitleg kort per moment |
| Onderzoek vóór keuzes | Hergebruik van 001/002-onderzoek; geen nieuwe leerclaims; inhoud expliciet *niet gevalideerd* |
| Privacy/dataminimalisatie | Alleen tellers; gasten niet gevolgd; geen getypte tekst; verwijderen blijft |
| Eerlijkheid | README/footer/spec zeggen: niet getoetst met kinderen, geen juridische vrijgave |

Geen schendingen; de constitution is nog een concept en wordt hier niet bekrachtigd.

## Ontwerp

- **Route** (`apps/course/route.py`): modules → momenten → `Step`s; `route_progress` telt unieke
  introductiestappen; `Practice` (herhaal/lang) en legacy-oefeningen staan buiten de teller.
- **Inhoud**: `curriculum.py` (module 1, onveranderd), `content_route.py` (modules 2–6),
  `content_repeat.py` (18 herhalingen + 6 lange teksten), `lexicon.py` (woordenlijstcontrole).
- **Toetsenbord**: `keyboard.py` met QWERTY-raster, vingertabel en hoofdletters via Shift van de
  andere hand; template `_keyboard.html`, optioneel en toegankelijk.
- **Views/URL's**: route-home met inklapbare modules, `herhalen/` hub, `exercise_detail` voor
  Step/Practice/legacy; zie [contracts/routes.md](contracts/routes.md).
- **Hosting**: zie [contracts/hosting.md](contracts/hosting.md): `deploy/setup.sh`, `compose.sh`,
  `backup.sh`, gescheiden `typgeit.env` (geheim) en `compose.env` (poort/bind/netwerk),
  optionele `docker-compose.proxy-network.yml` zonder extra services.

## Risico's en beperkingen

Inhoud niet getoetst met kinderen; geen echte NPM/DNS/SMTP-test; SQLite met één worker;
leestekenlabels verschillen per toetsenbordvariant. Zie [research.md](research.md).

## Structuur

```text
apps/course/{route,keyboard,content_route,content_repeat,lexicon,curriculum,views,urls}.py
templates/course/{home,exercise,practice,progress,_keyboard}.html
static/js/exercise.js · static_src/input.css · tests/e2e/typgeit.spec.js
deploy/{setup.sh,compose.sh,backup.sh,entrypoint.sh,env.example,compose.env.example}
docker-compose.yml · docker-compose.proxy-network.yml · Dockerfile
specs/003-volledige-cursus-hosting/{plan,research,data-model,quickstart,tasks}.md · contracts/
```
