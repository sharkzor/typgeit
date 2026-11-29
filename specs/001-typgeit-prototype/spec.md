# Feature Specification: Typgeit prototype

**Created**: 2026-11-28
**Status**: Afgebakend bouwprototype, niet vrijgegeven als gevalideerde cursus
**Input**: De initiatiefnemer vraagt nu te bouwen met de bestaande informatie,
inclusief `technical-context.md`. De eerdere assessment blijft een eerlijk
verslag van ontbrekend bewijs; dit verzoek is geen bewijs van effectiviteit.

## User Scenarios & Testing

### User Story 1 - Prettig oefenen (Priority: P1)

Een bezoeker probeert zonder account Nederlandstalige typeoefeningen in een
rustige, humoristische geitenomgeving. De oefening legt een doel uit, geeft
directe feedback en laat pauzeren, herstellen en opnieuw oefenen toe.

**Why this priority**: De kindervaring moet werkelijk geprobeerd kunnen worden.
**Independent Test**: Een bezoeker voltooit een proefles zonder registratie.

**Acceptance Scenarios**:
1. Een bezoeker kiest een oefening, leest uitleg en typt de getoonde tekst.
   Juiste en onjuiste tekens zijn herkenbaar zonder alleen kleur te gebruiken.
2. Na afronden verschijnen nauwkeurigheid, oefentijd en een vriendelijke
   aanmoediging. Er is geen diploma of belofte van beheersing.
3. Pauzeren telt niet als mislukking; hervatten en opnieuw proberen zijn mogelijk.

### User Story 2 - Eigen voortgang bewaren (Priority: P2)

Een gebruiker registreert zich zonder leeftijdsveld, bevestigt het e-mailadres,
meldt zich aan en ziet eigen oefenresultaten na een volgend bezoek terug.

**Why this priority**: Oefenen over meerdere bezoeken moet mogelijk zijn.
**Independent Test**: Registreren, bevestigen, oefenen, afmelden en opnieuw aanmelden.

**Acceptance Scenarios**:
1. Een nieuw account ontvangt een bevestigingsmail; onbevestigde accounts
   kunnen geen persoonlijke voortgang opslaan.
2. Resultaten zijn alleen voor de eigen gebruiker zichtbaar. Een anonieme
   proefles blijft beschikbaar en slaat geen persoonlijke voortgang op.
3. Een gebruiker kan het wachtwoord herstellen en het account met bijbehorende
   resultaten verwijderen.

### User Story 3 - Beheersbaar installeren (Priority: P3)

De beheerder configureert de toepassing en mailvoorziening zonder geheimen
in de broncode te plaatsen. Updates behouden de opgeslagen voortgang.

**Why this priority**: Het prototype moet ook buiten de ontwikkelmachine bruikbaar zijn.
**Independent Test**: De setup uitvoeren en configuratie controleren zonder echte mail.

**Acceptance Scenarios**:
1. De setup vraagt configuratie, verbergt wachtwoorden en overschrijft bestaande
   instellingen of gegevens niet ongemerkt.
2. Ontbrekende productie-instellingen stoppen met een duidelijke fout.
3. De beheerder kan bewust een testmail sturen; zonder mailconfiguratie gebruikt
   ontwikkeling uitsluitend lokale mailuitvoer.

### Edge Cases

- Onjuist/verlopen bevestigingsbewijs, dubbele registratie en vergeten wachtwoord.
- Foutieve invoer, plakken, lege invoer, zeer lange of gemanipuleerde resultaten.
- Netwerk- of opslagfout: toon de fout, beweer niet dat voortgang is opgeslagen.
- Pauzeren, tabblad verlaten en terugkomen zonder ongewenste tijdsdruk.
- Een gebruiker probeert de resultaten van een ander te bekijken.
- SMTP is onbereikbaar; het prototype maakt geen onbevestigd account geverifieerd.

## Requirements

### Functional Requirements

- **FR-001**: Toon een moderne, toegankelijke Nederlandstalige interface met
  geitenthema, rustige oefeningen en respectvolle humor.
- **FR-002**: Lever een beperkt oefenaanbod met uitleg, herhaling, betekenisvolle
  woorden en zinnen; geen vaste claim over benodigde lessen of leerduur.
- **FR-003**: Verwerk typefeedback direct, ondersteun foutcorrectie en pauzeren,
  en beoordeel nauwkeurigheid los van snelheid.
- **FR-004**: Bied registratie, bevestigingsmail, aanmelden, afmelden en
  wachtwoordherstel zonder geboortedatum of leeftijdsrestrictie.
- **FR-005**: Bewaar uitsluitend eigen resultaten voor bevestigde gebruikers;
  bezoekers kunnen oefenen zonder opgeslagen persoonlijke voortgang.
- **FR-006**: Geef duidelijke opslag- en mailfouten; valideer aangeboden resultaten.
- **FR-007**: Bied accountverwijdering inclusief resultaten en begrijpelijke
  uitleg over gegevens en prototypebeperkingen.
- **FR-008**: Bied installatie-instructies en herhaalbare setup met bescherming
  van geheimen en behoud van gegevens.
- **FR-009**: Vermeld dat dit een prototype is. Geen advertenties, externe
  tracking, sociale vergelijking, leerclaims of automatische publieke vrijgave.

### Key Entities

- **Gebruiker**: e-mailadres, aanmeldgegevens, bevestigingsstatus.
- **Oefening**: titel, leerdoel, uitleg, oefentekst en aandachtspunt.
- **Oefenresultaat**: eigenaar, oefening, moment, oefentijd en getelde
  aanslagen/fouten. Geen vrije getypte tekst opslaan.

## Success Criteria

### Measurable Outcomes

- **SC-001**: Alle aangeboden proeflessen kunnen zonder registratie worden voltooid.
- **SC-002**: Na een correct bevestigde registratie is een opgeslagen resultaat
  na opnieuw aanmelden terug te zien, en nooit in het overzicht van een ander.
- **SC-003**: Pauzetijd telt niet mee in de getoonde actieve oefentijd.
- **SC-004**: Accountverwijdering verwijdert alle gekoppelde oefenresultaten.
- **SC-005**: De belangrijkste bediening is met toetsenbord bereikbaar en
  feedback op fouten is ook zonder kleur te begrijpen.
- **SC-006**: Herhaalde setup en een normale herstart wissen geen gegevens.

## Assumptions

- Dit is een lokaal/afgeschermd prototype. Publiek gebruik met kinderen wacht
  op passende privacyafspraken en kindvalidatie; mailverificatie is geen
  ouderlijke toestemming. De onderzoeksbeslissing wordt niet omgezet in een go.
- Het eerste oefenaanbod demonstreert onderdelen van leren typen, niet een
  complete of bewezen leerlijn. AVI-classificatie en toetsenbordafbeeldingen
  worden niet verzonnen; een fysiek toetsenbord is de uitgangssituatie.
- Gebruik van e-mail/wachtwoord is de eerste aanmeldvorm. Geen sociale login,
  ouderdashboard, betalingen, schoolbeheer of dagelijkse verplichtingen.
- De container, opslag en gekozen programmeertaal worden in het plan uitgewerkt.
- De bestaande onderzoeksdoelen blijven open; de criteria hierboven beoordelen
  technische bruikbaarheid, niet bewezen leerwinst.
