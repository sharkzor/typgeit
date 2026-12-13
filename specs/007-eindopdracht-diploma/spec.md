# Feature Specification: Eindopdracht en typgeit-diploma

**Created**: 2026-12-13
**Status**: Gekozen productaanpassing; voorlopige norm, geen officieel certificaat
**Input**: "Heeft het eigenlijk iets van een eindopdracht, zodat we kunnen kijken of de
cursist snel en goed genoeg kan typen en dus een diploma verdient?" Via het keuzeformulier
koos de eigenaar: bouwen; norm **90% nauwkeurig én 20 woorden per minuut**; pas
beschikbaar **na de hele oefenroute**; **printbare diplomapagina met naam en datum**.

Dit vervangt bewust het punt "diploma" uit Out of Scope in
`.specify/assessments/typcursus/concept.md` voor deze afgebakende functie. Het diploma is
een beloning van de typgeit en geen officieel of extern erkend certificaat.

## Ontwerpkeuzes (met reden)

- **Nieuwe, ongeoefende teksten.** De eindopdracht gebruikt eigen teksten die nergens in
  de route, herhaalteksten of lange teksten voorkomen. Zo meet je typen en niet het
  onthouden van een bekende tekst. Elke poging krijgt een andere tekst uit een kleine
  verzameling dan de vorige poging.
- **Eén norm, gelijk aan module 6.** Minimaal 90% goede toetsen (ongerond) én minimaal
  20 gestandaardiseerde woorden per minuut (ongerond), in dezelfde poging. Dit is een
  eigen keuze, geen leeftijds- of schoolnorm.
- **Alleen met account.** Ontgrendelen hangt af van bewaarde routevoortgang; gasten hebben
  die niet. Gasten zien wat de eindopdracht is en hoe ze die kunnen bereiken.
- **Pauzeren mag, maar telt niet voor het diploma.** Pauzetijd telt niet mee in het tempo;
  door te pauzeren en vooruit te lezen zou het tempo kunstmatig hoger worden. Een poging
  met een pauze is daarom een oefenpoging. Dit staat vooraf duidelijk uitgelegd.
- **Naam alleen op het scherm.** Accounts hebben geen naam. De naam voor het diploma typ
  je op de diplomapagina; die wordt niet naar de server gestuurd of bewaard.
- **Geen blind-typen-claim.** De app kan niet zien of iemand naar het toetsenbord kijkt.
  Het diploma noemt snelheid en nauwkeurigheid, niet de techniek.

## User Scenarios & Testing

### User Story 1 - Eindopdracht doen (Priority: P1)

Een kind met een account dat de hele route heeft doorlopen, doet de eindopdracht.

**Independent Test**: Account met alle 136 routeopdrachten vrijgegeven opent de
eindopdracht, typt een nieuwe tekst en ziet of beide normen gehaald zijn.

**Acceptance Scenarios**:
1. Na de hele route verschijnt op de startpagina en op Mijn voortgang een duidelijke
   ingang "Eindopdracht". Vooraf staan de norm, de regel over pauzeren en de
   prototypegrens kort uitgelegd.
2. De eindopdracht is een tekst van ongeveer 250 tot 350 tekens die alleen tekens bevat
   die in de route zijn aangeleerd, en die niet voorkomt in andere oefeningen.
3. Het resultaat toont nauwkeurigheid en tempo elk met eigen status (gehaald / nog niet
   gehaald), plus de gewone sterren. Er is geen aftelklok tijdens het typen.
4. Haalt de poging beide normen zonder pauze, dan is het diploma verdiend en staat er een
   duidelijke link naar de diplomapagina.
5. Gemist of gepauzeerd: vriendelijke uitleg wat nog niet lukte. Opnieuw proberen kan
   onbeperkt, elke keer met een andere tekst dan de vorige poging. Stoppen mag altijd.
6. Dubbele opslag of een opslagretry maakt geen extra poging (bestaand gedrag).

### User Story 2 - Nog niet beschikbaar (Priority: P1)

**Acceptance Scenarios**:
1. Zolang de route niet helemaal is doorlopen, toont de ingang dat de eindopdracht na de
   route komt, met hoeveel opdrachten nog nodig zijn. De eindopdracht zelf is dan niet
   te starten; ook een directe link naar de eindopdracht stuurt terug met uitleg.
2. Gasten zien dezelfde uitleg met de tip een account te maken; zij kunnen de
   eindopdracht niet doen of opslaan.
3. Een ongeverifieerd account krijgt dezelfde melding als bij opslaan: bevestig eerst je
   e-mailadres.

### User Story 3 - Diploma bekijken en printen (Priority: P1)

**Acceptance Scenarios**:
1. Met een verdiend diploma toont de diplomapagina: een vrolijk typgeit-diploma, een
   veld voor de naam (alleen op dit scherm), de datum van de eerste geslaagde poging en de
   behaalde nauwkeurigheid en het tempo van die poging.
2. Printen geeft één nette pagina zonder menu, knoppen of voettekst; de naam staat erop.
3. Het diploma vermeldt "Typgeit-diploma", de normen, en klein dat het een beloning van
   de typgeit is en geen officieel certificaat.
4. Zonder verdiend diploma toont de pagina geen diploma maar de stand en de weg ernaartoe.
5. Latere, mindere pogingen nemen het diploma niet af. Een betere latere poging mag als
   "beste resultaat" verschijnen, maar de datum blijft die van de eerste keer slagen.

### User Story 4 - Samenhang met wissen en bestaande voortgang (Priority: P2)

**Acceptance Scenarios**:
1. "Alles wissen" verwijdert ook de eindopdrachtpogingen; het diploma verdwijnt dan.
2. Een modulereset wist geen eindopdrachtpogingen. Een al verdiend diploma blijft;
   opnieuw doen kan pas weer als de route weer helemaal is doorlopen.
3. Bestaande routevoortgang, sterren, doelen en vrije oefeningen veranderen niet.
   Eindopdrachtpogingen tellen niet mee voor de route of de herhaalplek.

### Edge Cases

- Precies 90% en precies 20 woorden per minuut (gehaald); net eronder (niet gehaald).
- Pauze door wegklikken of tabblad wisselen (automatische pauze) telt ook als pauze.
- Route doorlopen met een mix van oude, bewust-verder en gehaalde opdrachten.
- Twee tabbladen tegelijk; verloren opslagantwoord; herstart midden in de tekst.
- Gemanipuleerd verzoek met onjuiste tellers, verkeerde tekst of claim "geen pauze" van
  een niet-ontgrendelde gebruiker: wordt geweigerd of telt niet.
- Lange naam, lege naam, speciale tekens in de naam op het diploma; smal scherm; printen.

## Requirements

### Functional Requirements

- **FR-001**: Er is een eindopdracht met een verzameling van zes nieuwe teksten van
  250–350 tekens die alleen in de route aangeleerde tekens gebruiken en nergens anders
  voorkomen.
- **FR-002**: De eindopdracht is alleen te starten en op te slaan door een bevestigd
  account waarvan de hele route is doorlopen; anders volgt uitleg en geen opslag.
- **FR-003**: Een poging slaagt alleen bij ≥90% ongeronde nauwkeurigheid én ≥20
  ongeronde gestandaardiseerde woorden per minuut, zonder pauze, in dezelfde poging.
- **FR-004**: De server controleert de tellers tegen de gekozen tekst en bepaalt zelf of
  de poging slaagt; de browser kan geen geslaagd diploma afdwingen.
- **FR-005**: Een nieuwe poging gebruikt een andere tekst dan de vorige poging van die
  gebruiker.
- **FR-006**: Het diploma is afgeleid van de eerste geslaagde poging; latere pogingen
  verlagen het nooit. Totale reset verwijdert het; modulereset niet.
- **FR-007**: De diplomapagina is printbaar op één pagina en bevat naam (alleen in de
  browser, niet bewaard), datum, nauwkeurigheid, tempo, normen en de vermelding dat het
  geen officieel certificaat is.
- **FR-008**: Startpagina, Mijn voortgang en uitlegpagina tonen de eindopdracht en het
  diploma passend bij de stand (nog niet beschikbaar / beschikbaar / verdiend).
- **FR-009**: Privacytekst en README vermelden wat er bewaard wordt (of een poging een
  pauze had) en dat de naam niet wordt opgeslagen.
- **FR-010**: Bestaande gedrag (idempotente opslag, verouderde antwoorden, sterren,
  route, herhaalplek, wissen) blijft werken.

### Key Entities

- **Eindopdrachttekst**: één van de zes nieuwe teksten.
- **Eindopdrachtpoging**: een gewone poging op een eindopdrachttekst, met daarbij of er
  gepauzeerd is.
- **Diploma**: afgeleid van de eerste geslaagde eindopdrachtpoging.

## Success Criteria

### Measurable Outcomes

- **SC-001**: Een account met de hele route doorlopen kan in één poging zonder pauze met
  ≥90% en ≥20 woorden per minuut een diploma verdienen; met 89,9% of 19,9 lukt dat niet.
- **SC-002**: Zonder doorlopen route, als gast of zonder bevestigd e-mailadres kan geen
  enkele eindopdrachtpoging worden opgeslagen.
- **SC-003**: Een poging met pauze levert nooit een diploma op.
- **SC-004**: Twee opeenvolgende pogingen krijgen nooit dezelfde tekst.
- **SC-005**: De diplomapagina print op één A4 zonder menu en met de ingevulde naam.
- **SC-006**: Alle zes teksten bevatten alleen aangeleerde tekens en komen in geen enkele
  andere oefening voor (automatisch gecontroleerd).

## Assumptions

- De norm 90% / 20 woorden per minuut is een eigen keuze die aansluit op module 6; geen
  wetenschappelijke of officiële grens. De eigenaar test dit nu met zijn zoon.
- Geen leerkracht- of ouderrol, geen extra registratie van namen of leeftijden, geen
  pdf-generatie op de server; printen gebeurt via de browser.
- Een kleine databaseuitbreiding (of een poging gepauzeerd was) is toegestaan, met een
  migratie die bestaande gegevens ongemoeid laat.
