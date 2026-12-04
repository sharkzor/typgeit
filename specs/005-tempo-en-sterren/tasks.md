# Tasks: Tempo en sterren

- [x] T001 Beleid: `guidance.py` (`tempo_met`, `attempt_goal`, strikte `step_state`), `route.tempo_goal`, `ratings.accuracy_percent`
- [x] T002 Server: `_step_states`, save-payload `goal`, 409 bij `advance_step`, `_best_stars`, `practice_hub`/`home`/`progress`
- [x] T003 Gastopslag: `upgradeEntry`, `stateOfEntry(strict)`, `withBestStars`, `blockingEarlier`, `guest-home.js`
- [x] T004 Exercise-UI: doelenlijst, gescheiden status, actievolgorde in de DOM, start geblokkeerd voor gasten bij open tempostap
- [x] T005 Templates/CSS: `_best.html`, `_best_template.html`, compacte sterren op mobiel
- [x] T006 Tests: Django (103 totaal), JS (21), Playwright (27)
- [x] T007 Docs: README, privacy, deze artefacten
- [x] T008 Verificatie: ruff, tests, `makemigrations --check`, schermafbeeldingen bekeken

## Eindcontrole

De hoofdagent heeft Ruff, 103 Django-tests, 21 JS-tests, CSS-build, 27 browsertests
en migratiecontrole opnieuw uitgevoerd. De compacte mobiele kaart met vijf
sterren/beker en aparte doelstatus en het volledige resultaat met herhaalactie
zijn visueel bekeken, zonder tussenstand van de sterrenanimatie.

Productiecontainer afzonderlijk gebouwd en gestart op `127.0.0.1:18064` met eigen
testvolume: oude 004-passen en bewuste keuzes behouden toegang, oude open doelen
blijven dicht. Drie nieuwe nauwkeurige maar langzame pogingen geven geen
vrijstelling; dubbele opslag geeft geen extra poging; exact tempo halen opent
de volgende stap. Eigen beste sterren, HTTPS-proxyheaders en statische modules
gecontroleerd. Container, testvolume en eigen image daarna verwijderd.
Geen thuisuitrol of formele kindvalidatie uitgevoerd.
