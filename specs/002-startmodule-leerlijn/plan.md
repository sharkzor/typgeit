# Implementatieplan: Leerlijn en eerste startmodule

**Spec-map**: `specs/002-startmodule-leerlijn` (werkboom: branch `main`, geen aparte feature-branch) | **Datum**: 2026-11-29 | **Spec**: [spec.md](spec.md)
**Onderzoek**: [research.md](research.md) | **Contracten**: [contracts/oefenroutes.md](contracts/oefenroutes.md)
**Inhoud**: [curriculum.md](curriculum.md) is de redactionele bron voor de 24 opdrachten.

## Samenvatting

De bestaande Django-app krijgt één samenhangende module (6 oefenmomenten × 4
opdrachten) naast de zes losse proefoefeningen. Alle opdrachten gebruiken de
bestaande oefenpagina, bewaarroute en sterrenlogica. Voortgang wordt afgeleid uit
bestaande `Attempt`-rijen; er komt geen schema, tabel of nieuwe persoonsgegeven bij.

## Technical Context

- **Stack**: Python 3.15 / Django 6.1.3, allauth 65.23, Tailwind 4.3.5, ES-modules, SQLite. Geen nieuwe dependencies.
- **Tests**: Django `manage.py test`, `node --test`, Playwright (eigen poort 8765, eigen `data/e2e`), ruff.
- **Beperkingen**: schematisch toetsenbordfragment (s d f j k l e i + spatie), geen tijdslimiet, geen scorepoort, geen telemetrie.
- **Scope**: 24 opdrachten, 1 module; modules 2–6 blijven alleen roadmap in `curriculum.md`.

## Constitution Check (concept-grondwet, onbekrachtigd)

| Principe | Beoordeling |
|---|---|
| Kind centraal, geen druk | Geen timers, reeksen of scorepoorten; stoppen is een duidelijke keuze. |
| Onderzoek vóór keuzes | Volgorde en omvang zijn als hypothese benoemd; geen effectiviteitsclaim. |
| Leren/welzijn boven spel | Sterren blijven per opdracht; "geoefend" ≠ beheerst. |
| Privacy | Geen nieuwe gegevens; gasten worden niet gevolgd; verwijderen werkt via bestaande cascade. |
| Begrensd prototype | Kindvalidatie en privacybeoordeling blijven toekomstige stappen (zie `observatiehandleiding.md`). |

Geen schendingen; opnieuw gecontroleerd na ontwerp.

## Ontwerpbeslissingen (samenvatting; uitwerking in research.md)

1. **Inhoud als Python-data** (`apps/course/curriculum.py`): subklasse `Step` van `Exercise`
   met moment, positie, nieuwe toetsen, stijl (`drill`/`words`/`sentence`). Waarom: één
   getypeerde bron, testbaar op invarianten. Alternatief (JSON/DB) vergt migraties en seeding.
2. **Zelfde route en bewaarpad** `/oefening/<slug>/`; `lookup()` vindt zowel losse als modulestappen.
   Oude URL's en resultaten blijven geldig.
3. **Voortgang** = aantal verschillende modulestappen met ≥1 bewaarde `Attempt`. Alleen voor
   ingelogde gebruikers; volgende stap = eerste ongeoefende in volgorde.
4. **Vingerhulp** in de oefening: optionele knop (`aria-pressed`), tekstlabels, data uit een
   `json_script`; het toetsenbordfragment in de intro is statisch HTML/CSS.
5. **Afronding**: einde van een moment toont "Klaar voor nu" als primaire keuze, verder en herhalen als vrijwillig.

## Projectstructuur

```text
apps/course/curriculum.py          # module-inhoud, vingermap, voortgangsberekening
apps/course/views.py, exercises.py # lookup, home/exercise/progress context
templates/course/{home,exercise,progress}.html, _keyboard_fragment.html
static/js/exercise.js              # optionele vingerhulp
static_src/input.css               # stijlen in bestaande pastelstijl
apps/course/tests/test_curriculum.py, tests/e2e/typgeit.spec.js
specs/002-startmodule-leerlijn/{data-model,quickstart,tasks,observatiehandleiding}.md
```
