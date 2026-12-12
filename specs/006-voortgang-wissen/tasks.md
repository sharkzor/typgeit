# Tasks: Voortgang wissen en opnieuw beginnen

- [x] T001 Server: `_reset_scope`, `_reset_progress`, `reset_progress`, `reset_module`, URL's `voortgang/wissen/` en `voortgang/wissen/module/<int>/`
- [x] T002 Template `reset_progress.html` (aantallen, wat blijft, leeg geval, Nee terug) en `<details>` "Opnieuw beginnen" op `progress.html`
- [x] T003 Gast: `createGuestStore().clear()`, `guest-clear.js`, tweestapsbesturing op `explanation.html`, bfcache-herlaad in `guest-home.js`
- [x] T004 Docs: `privacy.html`, `README.md`, deze artefacten
- [x] T005 Tests: Django (`test_reset.py`, 14), JS (clear), Playwright (6: module, totaal, gast, geblokkeerde opslag, mobiel progress/confirm, mobiel gast)
- [x] T006 Verificatie: ruff, tests, `makemigrations --check`, CSS-build, schermafbeeldingen bekeken

## Eindcontrole

Ruff, 121 Django-tests, 22 JS-tests, CSS-build, 39 browsertests en migratiecontrole
uitgevoerd. Bekeken (360 px breed, animaties uit): de opties op Mijn voortgang
(opengeklapt), de bevestigingspagina met aantallen, de lege bevestigingspagina en de
gastbevestiging op de uitlegpagina.
