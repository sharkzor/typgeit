# Implementation Plan: Voortgang wissen en opnieuw beginnen

**Spec**: [spec.md](spec.md) · **Research**: [research.md](research.md) · **Contracts**: [contracts/reset-endpoints.md](contracts/reset-endpoints.md)

## Summary

Een ingelogde gebruiker wist op "Mijn voortgang" via een aparte bevestigingspagina alle eigen
pogingen en bewuste vervolgkeuzes, of die van één module. Gasten wissen de tabstatus op de
uitlegpagina met een tweestapsbevestiging in de browser. Echt verwijderen, geen schemawijziging.

## Technical Context

Python/Django 6.1, SQLite, vanilla JS-modules, Tailwind-build, Node test runner,
Playwright. Geen nieuwe afhankelijkheden, geen migratie (`makemigrations --check` blijft schoon).

## Design

- **Views** (`views.py`): `reset_progress` en `reset_module` zijn dunne `@login_required`
  wrappers (GET/POST) rond `_reset_progress`. `_reset_scope(user, module)` bouwt twee
  querysets, altijd gefilterd op `user`; voor een module op de routestap-slugs plus de
  `herhaal-{n}-*`-slugs (pogingen) en de routestap-slugs (keuzes).
- **GET** toont `reset_progress.html` met exacte aantallen en nooit een wijziging; bij nul
  items staat er "niets te wissen" zonder bevestigknop. **POST** (CSRF via middleware) wist
  in `transaction.atomic()`, zet een succesbericht (of "niets te wissen") en stuurt naar `home`.
- **Afgeleide staat**: `_step_states`, `_best_stars`, `route_progress` en de tempoverwijzing
  lezen elke request opnieuw uit `Attempt`/`RouteAdvance`; er is geen cache of schaduwstaat
  (zie research). Daarom is na wissen niets meer te herstellen of te herberekenen.
- **Voortgangspagina**: een rustige `<details class="reset-options">` ("Opnieuw beginnen")
  boven de accountlink, alleen als er iets bewaard is; totaal plus één link per module
  "Module N · titel" met aantal pogingen.
- **Gast** (`guidance.js`): `createGuestStore().clear()` wist geheugen én `sessionStorage`
  en geeft `false` zonder bruikbare opslag. `guest-clear.js` (alleen niet-ingelogd, alleen
  op `/uitleg/`) toont de optie, vraagt "Weet je het zeker?" (Ja/Nee, focus naar de vraag,
  `role="status"`-melding) en doet geen netwerkverzoek. `guest-home.js` herlaadt bij een
  bfcache-herstel zodat gewiste sterren niet blijven staan.
- **Teksten**: privacy en README noemen zelf wissen, onomkeerbaar, en de gasttab.

## Constitution / risks

Dataminimalisatie: wissen is echt verwijderen en er wordt niets gelogd of bewaard. Risico:
een open tabblad met een lopende opslag maakt na de reset nog één geldige nieuwe poging
(US3.5). Wie zekerheid wil maakt eerst een back-up (`deploy/backup.sh`).
