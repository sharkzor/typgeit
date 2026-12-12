# Feature Specification: Voortgang wissen en opnieuw beginnen

**Created**: 2026-12-12
**Status**: Gekozen aanpassing; kleine, onomkeerbare gegevensfunctie
**Input**: "Kan je een optie toevoegen om de progressie te wissen (dus dan begin je
opnieuw)? Vooral handig nu we aan het testen zijn. Totale reset en misschien ook per
module?" De eigenaar liet het ontwerp aan ons over.

## Ontwerpkeuzes (met reden)

- **Echt wissen, niet verbergen.** Pogingen worden verwijderd in plaats van met een
  "reset-moment" genegeerd. Dat houdt tellingen, sterren, doelstatus en tempoverwijzingen
  eenvoudig en juist, en past bij dataminimalisatie. Gevolg: onomkeerbaar, dus altijd
  een bevestigingsstap met duidelijke aantallen.
- **Twee niveaus**: alles, of één module. Geen losse "alleen sterren" of "alleen tempo".
- **Module = de routeopdrachten van die module plus de herhaalteksten van die module.**
  Losse proefoefeningen en de zes lange teksten horen bij geen enkele module en worden
  alleen bij een totale reset gewist.
- **Bevestigen zonder wachtwoord.** Anders dan accountverwijdering blijft het account
  bestaan; een tweestapsbevestiging (aparte pagina, aantallen, "Nee, terug") volstaat.
- **Gasten** hebben alleen tijdelijke tabstatus; zij kunnen die per tabblad wissen
  (alleen totaal; per module voegt voor een tijdelijke tabstatus weinig toe).

## User Scenarios & Testing

### User Story 1 - Alles opnieuw beginnen (Priority: P1)

Een aangemeld kind of begeleider wist alle bewaarde voortgang en begint bij opdracht 1.

**Independent Test**: Account met pogingen, een bewuste "toch verder"-keuze, sterren en
een lange-teksttempo wissen; daarna ziet de startpagina een lege route.

**Acceptance Scenarios**:
1. Op "Mijn voortgang" staat een rustige, niet-opvallende optie om opnieuw te beginnen;
   zij is niet de primaire actie en komt niet op de oefenpagina's of resultaatschermen.
2. De optie leidt naar een aparte bevestigingspagina die vooraf toont wat verdwijnt
   (aantal bewaarde pogingen, aantal bewuste vervolgkeuzes) en dat het niet ongedaan
   te maken is. Alleen een bewuste klik op de bevestigknop wist; "Nee, terug" wist niets.
3. Na bevestigen zijn alle eigen pogingen en vervolgkeuzes weg: de route toont 0 van 136
   geoefend, geen "nog oefenen", geen beste sterren en geen tempoverwijzing; de eerste
   opdracht is de volgende stap en nergens blokkeert een oude herkansing.
4. Het account, e-mailadres, wachtwoord en bevestiging blijven bestaan; je blijft
   ingelogd. Er verschijnt een korte bevestigingsmelding.
5. Nogmaals wissen zonder gegevens geeft geen fout: de pagina meldt dat er niets te
   wissen is.

### User Story 2 - Eén module opnieuw beginnen (Priority: P1)

Een gebruiker wist alleen de voortgang van één module.

**Acceptance Scenarios**:
1. Per module staat op "Mijn voortgang" dezelfde rustige optie, met het modulenummer en
   -titel. De bevestigingspagina noemt aantallen en wat blijft staan.
2. Alleen pogingen en vervolgkeuzes van die module (route en herhaalteksten van die
   module) verdwijnen. Andere modules, losse proefoefeningen en lange teksten blijven.
3. Daarna staat de module weer op 0, de route-"volgende stap" springt terug naar de
   eerste niet-vrijgegeven opdracht (kan in de gewiste module liggen), en gewiste
   opdrachten zijn weer "nog niet geoefend".
4. Voortgang in latere modules blijft behouden en wordt niet opnieuw geblokkeerd;
   een gewiste eerdere opdracht blokkeert latere stappen niet (geen openstaande
   herkansing, want er zijn geen pogingen meer). De bevestigingspagina zegt dit.
5. Een onbekend of ongeldig modulenummer geeft "niet gevonden", geen wissing.

### User Story 3 - Veilig en voorspelbaar (Priority: P1)

**Acceptance Scenarios**:
1. Alleen de ingelogde gebruiker kan eigen gegevens wissen; nooit die van een ander,
   ook niet met een gemanipuleerd verzoek.
2. Wissen gebeurt alleen via een POST met CSRF-controle. Een GET toont alleen de
   bevestigingspagina en wist nooit iets (ook niet via een link of prefetch).
3. Niet-ingelogde bezoekers worden naar aanmelden gestuurd.
4. Een mislukte of onderbroken wissing laat geen half resultaat achter (alles of niets).
5. Een nog lopende opslag uit een open tabblad kan na de reset nog één nieuwe poging
   aanmaken; dat is een nieuwe, geldige poging en geen fout.

### User Story 4 - Gast: tabblad leegmaken (Priority: P2)

Een gast kan wissen wat het huidige tabblad onthoudt (herkansingen, beste sterren).

**Acceptance Scenarios**:
1. Op de uitlegpagina staat voor gasten een optie "Wis wat dit tabblad onthoudt" met een
   tweestapsbevestiging op dezelfde pagina; alleen voor gasten zichtbaar.
2. Na bevestigen is de tijdelijke staat weg: geen beste sterren, geen open herkansing,
   niets meer onthouden; er gaat niets naar de server.
3. Zonder beschikbare browseropslag is er niets te wissen en dat wordt eerlijk gemeld.

### Edge Cases

- Wissen met alleen oude (eerdere beleidsversie) pogingen en met een bewuste keuze.
- Module 6 (herhaalteksten) en module 1 (start-opdrachten met andere slug-vorm).
- Gebruiker met nul pogingen; gebruiker met alleen losse proefoefeningen.
- Dubbelklik of tweemaal bevestigen; twee tabbladen tegelijk.
- Accountverwijdering blijft los werken en verandert niet.

## Requirements

### Functional Requirements

- **FR-001**: Een ingelogde gebruiker kan al zijn bewaarde pogingen en bewuste
  vervolgkeuzes wissen (totale reset) na een aparte bevestiging.
- **FR-002**: Een ingelogde gebruiker kan per module de pogingen en vervolgkeuzes van de
  routeopdrachten en herhaalteksten van die module wissen na een aparte bevestiging.
- **FR-003**: Losse proefoefeningen en lange teksten worden alleen bij een totale reset
  gewist.
- **FR-004**: De bevestigingspagina toont vooraf wat verdwijnt en wat blijft, en meldt als
  er niets te wissen is.
- **FR-005**: Wissen werkt alleen via POST met CSRF en alleen op eigen gegevens; GET wist
  nooit; anonieme gebruikers worden doorverwezen naar aanmelden.
- **FR-006**: Na wissen zijn status, tellers, beste sterren, herkansingen en
  tempoverwijzingen volledig afgeleid van de overgebleven gegevens; geen schaduwstaat.
- **FR-007**: Account, e-mailadres, sessie en alle gegevens van andere gebruikers blijven
  ongemoeid. De gewiste gegevens worden niet bewaard of gelogd.
- **FR-008**: De wissing is atomair (alles of niets) en herhaalbaar zonder fout.
- **FR-009**: Gasten kunnen de tabblad-staat wissen met tweestapsbevestiging; zonder
  beschikbare opslag wordt dat eerlijk gemeld.
- **FR-010**: Privacytekst en README noemen dat je voortgang zelf kunt wissen en dat dit
  niet ongedaan te maken is; geen databaseschemawijziging.

### Key Entities

- **Poging** en **Bewuste vervolgkeuze**: de te wissen gegevens per gebruiker.
- **Module-afbakening**: de routeopdrachten en herhaalteksten van één module.

## Success Criteria

### Measurable Outcomes

- **SC-001**: Na een totale reset toont de startpagina 0 van 136 geoefend, 0 doel gehaald,
  geen beste sterren en geen open herkansing voor die gebruiker.
- **SC-002**: Na een modulereset zijn precies de pogingen van die module (route en
  herhaalteksten) weg; het aantal pogingen van alle andere onderdelen is gelijk gebleven.
- **SC-003**: Geen enkel verzoek zonder POST, zonder CSRF of als ander gebruiker wist
  gegevens; een GET wijzigt niets.
- **SC-004**: Een tweede wissing direct na de eerste slaagt zonder fout en wist niets extra.
- **SC-005**: Een gast kan in twee bevestigde stappen de tabblad-staat leegmaken zonder
  serververkeer.

## Assumptions

- Dit is een tweetraps bevestiging zonder wachtwoord; de eigenaar wil het vooral voor
  testen en voor opnieuw beginnen. Wachtwoordbevestiging is niet nodig omdat het account
  blijft bestaan.
- Geen "ongedaan maken", geen archief en geen ouderrol. Wie zekerheid wil, maakt eerst
  een back-up (`deploy/backup.sh`).
- Wissen is een bewuste, rustig geplaatste actie op "Mijn voortgang"; geen kindgerichte
  promotie en geen invloed op leerdoelen of beleid van eerdere features.
