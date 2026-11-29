# Onderzoek en ontwerpkeuzes: startmodule

Geen nieuw extern onderzoek; dit legt vast wat [plan.md](plan.md), [curriculum.md](curriculum.md)
en [spec.md](spec.md) al uitgangspunt maken.

## Beslissingen

| # | Beslissing | Reden | Overwogen alternatief |
|---|---|---|---|
| 1 | Inhoud als Python-data in `apps/course/curriculum.py` (`Step` als subklasse van `Exercise`) | Een getypeerde bron, testbaar op invarianten (slugs, toetsen per moment, geen onbekende letters) | JSON of database: vraagt migraties en seeding, geen winst voor 24 opdrachten |
| 2 | Bestaande routes en bewaarpad hergebruiken, slugs `start-M-N` | Oude URL's en resultaten blijven geldig; geen nieuwe aanvalsvlakte (zie [contracts/oefenroutes.md](contracts/oefenroutes.md)) | Aparte module-routes: dubbele validatie en opslag |
| 3 | Voortgang afleiden uit `Attempt`-rijen, alleen voor ingelogde gebruikers | Geen schema of nieuwe persoonsgegevens; gasten worden niet gevolgd | Aparte voortgangstabel: nieuwe gegevens, synchronisatieproblemen |
| 4 | Optionele vingerhulp (knop, tekstlabels) en statisch toetsenbordfragment | Hulp zonder dwang; kleur is nooit de enige aanwijzing | Verplichte hulp of live toetsenbord: leidt af, meer complexiteit |
| 5 | Einde van een moment: "Klaar voor nu" als primaire keuze | Past bij spreiden en rust; geen druk om door te gaan | Automatisch doorgaan: druk, tegen de grondwet-principes |
| 6 | Sterren per opdracht, geen scorepoort | "Geoefend" is niet "beheerst"; geen blokkades | Poorten op nauwkeurigheid: ontmoedigend zonder bewijs |

## Grenzen van het bewijs

- Volgorde (f/j, d/k, s/l, e/i, woorden, zinnen) en omvang (6 momenten x 4 opdrachten) zijn
  een hypothese, geen bewezen effectieve leerlijn.
- Er is nog geen gebruiksproef met kinderen; de [observatiehandleiding](observatiehandleiding.md)
  bereidt die voor. Kindvalidatie en privacybeoordeling blijven toekomstige stappen.
- Het toetsenbordfragment is schematisch (s d f j k l e i en spatie); de volledige toetsenrij
  wordt niet nagebootst, dus uitleg beschrijft relatieve posities (links/rechts naast).
- Modules 2-6 zijn alleen roadmap in `curriculum.md`.
