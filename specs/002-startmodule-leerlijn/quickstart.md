# Quickstart: valideren

```bash
uv run ruff check . && uv run ruff format --check .
uv run manage.py test apps.course.tests
npm run test:js
npm run build:css
npm run test:e2e        # eigen server op poort 8765 en data/e2e
```

Verwacht: alle tests slagen; screenshots in `test-results/` (genegeerd door git):
`module-home*.png`, `module-exercise*.png`, `module-moment-end.png`.

Handmatig (met `uv run manage.py runserver`): open `/`, kies "Start" en doorloop moment 1
zonder account; als gast verschijnt de melding dat voortgang niet wordt onthouden. Kindgebruik
valt hier niet onder; zie [observatiehandleiding.md](observatiehandleiding.md).

Contract van de oefenroutes: [contracts/oefenroutes.md](contracts/oefenroutes.md). Keuzes: [research.md](research.md).
