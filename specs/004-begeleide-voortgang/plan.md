# Implementatieplan: Begeleide voortgang en persoonlijk tempo

**Spec**: [spec.md](spec.md) · **Onderzoek**: [evidence.md](evidence.md)
**Datum**: 2026-12-04 · **Branch**: `main` (geen featurebranch nodig; basis `2d77b67`)

## Samenvatting

Een bounded wijziging bovenop de bestaande route. Een routepoging wordt beoordeeld op 90%
**ongeronde** nauwkeurigheid (`100·juist ≥ 90·(juist+fout)`, dus 89,5% haalt het doel niet). De
sterren (60/75/85/95 op afgeronde nauwkeurigheid) en bekers blijven ongewijzigd. Na een eerste
gemist doel is één complete herkansing nodig; na de tweede lage poging mag het kind bewust "Toch
verder, later oefenen" kiezen. Lange eindteksten krijgen een los persoonlijk tempo-element.
Geen nieuwe dependencies, geen rol/dashboard, geen globale vergrendeling van nooit bezochte modules.

## Technische context

Python 3.15, Django 6.1.3, allauth, SQLite, browser-ES-modules, Tailwind, node:test, Playwright.
Alle versies ongewijzigd. Geen openstaande NEEDS CLARIFICATION: de eigenaar koos de tussenvorm
en het aparte tempodoel; de 90%-grens is een voorlopige beleidskeuze (geen norm).

## Constitution-check

De constitution is nog een concept/prototype; er worden geen leereffect- of validatieclaims gemaakt.

| Principe | Beoordeling |
|---|---|
| Kind centraal, geen beschaming | Vriendelijke tip, vingerhulp, stoppen altijd, nooit meer dan één verplichte herkansing |
| Onderzoek vóór keuzes | Zie evidence.md; grens expliciet voorlopig, tempo apart van sterren |
| Privacy/dataminimalisatie | Alleen tellers + willekeurig poging-id + keuze + afgeleide tempo-referentie; gasttoestand alleen in `sessionStorage` van de tab, geen server, geen tekst |
| Eerlijkheid | Privacytekst, README en UI: geoefend ≠ doel gehaald ≠ beheerst |

Dit vervangt bewust het eerdere "geen poort" uit specs 002/003 voor de routeopdrachten; vrije
herhaalteksten, losse samples en stoppen blijven ongemoeid.

## Ontwerp

- **Beoordeling** (`apps/course/guidance.py`): constanten (90, 150 tekens, 20 000 ms), `goal_met`,
  `step_state` (afgeleid uit pogingen + keuze), tempo-berekening. Spiegel in `static/js/guidance.js`
  (zelfde drempels, door de pagina als JSON doorgegeven; node-getest).
- **Staat per routestap** (afgeleid, niet opgeslagen): `none` → `retry` (1 nieuwe lage poging) →
  `choice` (≥2) → `advanced` (bewuste keuze). `met` zodra één nieuwe poging ≥90% is. `legacy` bij
  een poging van vóór deze update (geoefend, nooit retroactief geblokkeerd). Prioriteit:
  `met` > `advanced` > `legacy` > `choice` > `retry` > `none`. Alleen `retry`/`choice` gaten.
- **Data** (migratie `0002`): `Attempt.attempt_id` (UUID, uniek per gebruiker, idempotentie),
  `Attempt.goal_version` (0 = oud, 1 = begeleid), model `RouteAdvance(user, slug)` voor de keuze.
  Oude meetgegevens blijven ongewijzigd (leeg id, versie 0). Migratie `0003` voegt een nullable
  `tempo_reference_wpm` toe voor de vaste vergelijking. Voorwaarts migreerbaar, niets gewist.
- **Server** (`views.py`): `save_result` accepteert `attempt_id`, maakt per id één poging
  (unieke databasebeperking; herhaling → 200 zonder nieuwe rij, afwijkende tellers → 409) en antwoordt met
  beoordeling, actuele staat en tempo. `advance_step` (POST) legt de keuze vast, alleen bij staat
  `choice`. `exercise_detail` stuurt een ingelogde gebruiker naar de eerste openstaande herkansing
  bij een *latere* routestap; eerdere stappen, herhaalteksten, samples en home blijven open.
  `route_progress` krijgt per-stapstaten: geoefend / doel gehaald / nog oefenen; `next` is de eerste
  niet-doorgelaten stap, dus een lage laatste stap voltooit de route niet.
- **Tempo** (alleen `lang-1..6`): geschikt = ≥90% ruwe nauwkeurigheid, ≥150 tekens, ≥20 s actief.
  `wpm = tekens/5 / actieve minuten`, op hele getallen afgerond (half omhoog) voor weergave én
  vergelijking. Referentie = laatste geschikte poging die de pagina vóór het starten kende;
  het verstuurde id wordt gecontroleerd en de afgeleide WPM op de nieuwe poging bewaard.
  Doel = referentie + 1. Een andere tab verandert deze vaste vergelijking niet. Na opslaan
  wordt de referentie voor de volgende poging vernieuwd. Ongeschikte pogingen worden geen
  nieuw referentiepunt; geen invloed op sterren of toegang.
- **Client** (`exercise.js`, `guidance.js`): attempt-id per voltooide poging (hergebruikt bij
  "Opnieuw opslaan"), token tegen verouderde antwoorden na herstart, `sessionStorage`-gaststaat per tab
  (met expliciete melding als opslag niet beschikbaar is), resultaatpaneel met doel, tempo en
  keuzeknop. Doorgaanknoppen blijven verborgen tot de begeleiding ze toestaat (opslag lukt).
- **Weergave**: home, routeoverzicht en Mijn voortgang tonen geoefend / doel gehaald / nog oefenen
  met links; privacytekst en README bijgewerkt.

## Risico's en beperkingen

Geen kindvalidatie; 90% is voorlopig. Gastbegeleiding is instructief (nieuwe tab omzeilt het).
Meerdere tabs: de server is leidend; verouderde tabs tonen de serveruitkomst na opslaan. Tempo is
een meting van één poging, niet van vaardigheid. Zie [research.md](research.md).

## Structuur

```text
apps/course/{guidance.py,models.py,views.py,route.py,urls.py,migrations/0002_*.py,migrations/0003_*.py}
static/js/{guidance.js,exercise.js,guest-home.js} · static_src/input.css
templates/course/{exercise,home,progress,practice,privacy}.html
apps/course/tests/test_guidance.py · tests/js/guidance.test.js · tests/e2e/typgeit.spec.js
specs/004-begeleide-voortgang/{plan,research,data-model,quickstart,tasks}.md · contracts/
```
