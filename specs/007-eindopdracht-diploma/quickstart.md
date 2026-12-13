# Quickstart: validatie

Voorwaarden: `uv sync`, `npm ci`; op deze machine eerst
`export DYLD_LIBRARY_PATH=/opt/homebrew/Cellar/llhttp/9.4.3/lib PATH=/opt/homebrew/opt/node/bin:$PATH`.

```bash
uv run ruff check . && uv run ruff format --check .
TYPGEIT_DEBUG=1 TYPGEIT_DATA_DIR=data/unittest uv run manage.py test
TYPGEIT_DEBUG=1 TYPGEIT_DATA_DIR=data/unittest uv run manage.py makemigrations --check --dry-run
npm run test:js && npm run build:css && npm run test:e2e
```

## Scenario's (zie de tests)
1. **Content** (`test_exam.py`): zes teksten, 250–350 tekens, alleen aangeleerde tekens, geen 25-teken-overlap.
2. **Vergrendeld**: gast, ongeverifieerd, route niet af → uitleg, opslaan 403.
3. **Normen**: exact 90%/20 wpm slaagt; 89,9%/19,9 niet; pauze nooit.
4. **Rotatie**: volgende poging een andere tekst.
5. **Diploma**: datum blijft van de eerste geslaagde poging; totale reset verwijdert, modulereset niet.
6. **Browser** (`typgeit.spec.js`, account `e2e-exam`): route compleet (seed), examen halen met tijdsverschuiving,
   diplomalink, naam typen, printemulatie zonder menu; mislukte poging met Escape; vergrendeld account; 360 px zonder overloop.
