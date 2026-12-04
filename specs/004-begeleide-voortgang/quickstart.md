# Quickstart en handmatige controle: Begeleide voortgang

## Update van een bestaande installatie

1. Back-up: `deploy/backup.sh` (bevat e-mailadressen en hashes; kopieer buiten de host).
2. `git pull && deploy/compose.sh up -d --build` — migraties `0002` en `0003` draaien bij start, data blijft.
3. Oude pogingen, sterren, bekers en toegang blijven; oude afrondingen heten "geoefend".

## Automatisch

```sh
export TYPGEIT_DEBUG=1
uv run ruff check . && uv run ruff format --check .
TYPGEIT_DATA_DIR=data/unittest uv run manage.py test
uv run manage.py makemigrations --check --dry-run
npm run test:js && npm run build:css && npm run test:e2e
```

## Handmatig (met account)

1. Open een nieuwe routeopdracht, typ met veel fouten (<90%): geen "Volgende opdracht", wel
   "Opnieuw proberen" en vingerhulp. Sterren blijven kloppen met de nauwkeurigheid.
2. Ga naar een latere stap via de adresbalk: je komt terug bij de openstaande opdracht.
3. Doe de herkansing opnieuw te laag: "Toch verder, later oefenen" verschijnt naast "Nog een keer".
4. Kies verder: home en Mijn voortgang tonen "nog oefenen" met link. Een latere nauwkeurige poging
   maakt er "doel gehaald" van.
5. Zet de server uit tijdens opslaan: foutmelding, "Opnieuw opslaan" maakt geen extra poging.
6. Lange tekst (`/herhalen/` → Langere teksten): twee pogingen ≥90% en ≥20 s; de tweede toont
   vorige/ doel/ nu in w/m. Sterren veranderen niet; mis je het doel, dan staat er geen blokkade.

## Handmatig (gast)

Zelfde stappen 1 en 3 in één tab; herlaad: de begeleiding blijft tot de tab sluit. Een nieuwe tab begint
opnieuw (instructief, geen beveiliging).
