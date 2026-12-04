# Feature Specification: Begeleide voortgang en persoonlijk tempo

**Created**: 2026-12-04
**Status**: Door eigenaar gekozen aanpassing; te evalueren in gebruik
(Gedeeltelijk vervangen door `specs/005-tempo-en-sterren`: routestappen zonder nieuwe toetsen eisen nu ook tempo; dit document blijft de auditgeschiedenis.)
**Input**: Onderzoek hoe fouten, herhaling en tempo beter meegenomen kunnen
worden; implementeer met Sonnet 5.5, commit en push na controle.
Eigenaar kiest één verplichte herkansing na een te lage nauwkeurigheid,
daarna bewust verder mogen, plus een apart persoonlijk tempodoel bij lange teksten.

## User Scenarios & Testing

### User Story 1 - Eén keer gericht opnieuw oefenen (Priority: P1)

Een kind krijgt na een onnauwkeurige routeopdracht niet meteen dezelfde
uitnodiging om verder te gaan als na een nauwkeurige poging.

**Why this priority**: De huidige route telt alleen afronden en begeleidt een
kind dat moeite heeft onvoldoende.
**Independent Test**: Een nieuwe routeopdracht afronden onder 90%, één keer
volledig opnieuw doen, en daarna zo nodig bewust verder kiezen.

**Acceptance Scenarios**:
1. Het doel staat vooraf kort uitgelegd. Bij ten minste 90% nauwkeurigheid
   mag het kind meteen verder, onafhankelijk van snelheid.
2. Na de eerste complete poging onder 90% is opnieuw oefenen de primaire actie.
   De volgende routestap is nog niet beschikbaar via de begeleide doorstroom.
   Vingerhulp en een korte vriendelijke tip ondersteunen de herkansing.
3. Na een tweede complete poging onder 90% blijven herhalen en hulp mogelijk,
   maar komt "Toch verder, later oefenen" beschikbaar. Alleen die bewuste keuze
   telt als doorgaan zonder doel gehaald; tweede poging alleen niet.
4. Stoppen/pauzeren mag altijd. Herstarten of opnieuw opslaan van dezelfde
   poging telt niet als een complete herkansing.
5. Bij verlaten en terugkomen blijft een geregistreerde gebruiker bij de
   nog vereiste herkansing uitkomen. Een rechtstreekse link naar een latere
   routestap omzeilt een actieve herkansingsverplichting niet.
6. Na doel gehaald of bewust verder komt er geen eindeloze nieuwe blokkade
   door nog een extra vrijwillige mislukte poging op dezelfde opdracht.

### User Story 2 - Eerlijke, behouden voortgang (Priority: P1)

Een kind ziet het verschil tussen geoefend, doel gehaald en later nog oefenen,
zonder bestaande resultaten kwijt te raken.

**Why this priority**: De nieuwe begeleiding mag historische sterren niet
afnemen of oude voortgang onterecht als bewezen nauwkeurigheid presenteren.
**Independent Test**: Oude resultaten laden, nieuwe hoge/lage pogingen opslaan,
bewust verder kiezen, herhalen en met een ander account terugkomen.

**Acceptance Scenarios**:
1. Bestaande pogingen, sterren en bekers blijven ongewijzigd. Een oude
   afgeronde stap blijft toegankelijk en wordt niet retroactief geblokkeerd.
2. Oude afrondingen zonder nieuwe beoordeling heten geoefend, niet
   automatisch "doel gehaald". Nieuwe nauwkeurige pogingen kunnen dat wel tonen.
3. Nieuwe doorstroom gebruikt doel gehaald of bewust verder na herkansing,
   niet alleen het bestaan van een opgeslagen poging.
4. Een overgeslagen doel blijft als "nog oefenen" terug te vinden, met link
   naar de betreffende opdracht. Een latere nauwkeurige poging werkt dit bij.
5. Herhaalde opslag, dubbele klikken en verouderde antwoorden maken geen
   extra pogingen, geen onterechte doorstroom en geen resultaten van een ander.
6. Bewaren kan falen: de fout blijft zichtbaar, opnieuw opslaan is mogelijk,
   maar er wordt niet beweerd dat de accountvoortgang bijgewerkt is.

### User Story 3 - Persoonlijk tempo, pas bij lange teksten (Priority: P2)

Een kind oefent later vlotter typen met behoud van nauwkeurigheid, zonder
dat de introductielessen snelheid afdwingen.

**Why this priority**: Snelheid hoort bij de uiteindelijke vaardigheid, maar
een vaste minimumsnelheid voor beginners is niet onderbouwd.
**Independent Test**: Twee nauwkeurige pogingen op dezelfde lange tekst met
verschillende actieve tijden; ook een langzame beginnersopdracht afronden.

**Acceptance Scenarios**:
1. Sterren en beker blijven uitsluitend de bestaande nauwkeurigheidsbeloning.
   De tekst zegt expliciet dat sterren geen snelheid of beheersing bewijzen.
2. De bestaande zes lange eindteksten krijgen een afzonderlijk tempo-element.
   Een eerste geschikte poging geeft een persoonlijk startpunt; een volgende
   krijgt een uitnodiging iets vlotter te typen met behoud van nauwkeurigheid.
3. Het doel is één gestandaardiseerd woord per minuut boven de vorige eigen
   geschikte poging op dezelfde tekst. Het vorige referentiepunt wordt vóór
   de huidige poging vastgelegd en de huidige poging vergelijkt niet met zichzelf.
4. Alleen complete pogingen met minstens 90% nauwkeurigheid, minstens
   150 tekens en minstens 20 seconden actieve tijd vormen een referentie.
   Ongeschikte pogingen leveren geen nieuw record of tempo-succes op.
5. Pauzes tellen niet mee. Foutieve aanslagen verhogen het tempo niet.
   Bij lage nauwkeurigheid staat rustig opnieuw oefenen boven sneller typen.
6. Een gemist tempodoel blokkeert geen inhoud, vermindert geen sterren en
   ontneemt geen beker. Geen live aftelklok, ranglijst of vergelijking met kinderen.
7. Een gast ziet een tempo-uitkomst indien meetbaar, maar geen verzonnen
   persoonlijk verleden of bewaarde voortgang.

### User Story 4 - Vrij proberen en veilig bijwerken (Priority: P2)

Een gast kan oefenen zonder account; een bestaande installatie kan de
wijziging overnemen met behoud van gegevens.

**Why this priority**: Gastgebruik en het thuis gehoste product bestaan al.
**Independent Test**: Gast-herkansing in dezelfde tab, update met bestaande
gegevens en terugkerende geregistreerde gebruiker.

**Acceptance Scenarios**:
1. De begrensde herkansing werkt ook voor gasten binnen dezelfde browsertab.
   Tijdelijke begeleiding is expliciet tijdelijk; geen persoonlijke
   gastresultaten op de server, geen ruwe getypte tekst opslaan.
2. Gastbegeleiding mag minimale tijdelijke toestand bewaren tot de tab sluit,
   mits de privacytekst dat eerlijk vermeldt. Een nieuwe tab/sessie is geen
   beveiligingsmechanisme om een kind tot oefenen te dwingen.
3. Vrije herhaalteksten en losse samples blijven beschikbaar om rustiger
   of anders te oefenen. Ze kunnen een routeherkansing niet als behaald afvinken.
4. Alleen een actieve eerste mislukte poging vraagt eerst dezelfde opdracht
   opnieuw: er komt geen nieuwe algemene vergrendeling van nog nooit bezochte
   modules of een uitgevonden toetsprerequisiet.
5. Installatie blijft achter de bestaande proxy op poort 8063 werken.
   Eventuele gegevenswijzigingen zijn voorwaarts migreerbaar; geen gegevens wissen.

### Edge Cases

- 89,5% die afgerond 90% lijkt; 90% exact; een sterrenbeloning zonder doel gehaald.
- Herstart, pauze, dubbele POST, opslagretry na verloren response, meerdere tabs.
- Twee lage pogingen zonder expliciete keuze; een oude hoge poging gevolgd
  door een lage; oude afronding vóór de update.
- Direct openen van een latere routeopdracht tijdens een vereiste herkansing.
- Laatste routeopdracht: geen onterechte volledige afronding na een lage score.
- Herhaal-/samplepogingen tellen niet als nieuwe routevoortgang.
- Te korte of te snelle tempometing, afrondingsverschil, verkeerde tekst als
  referentie, herhaalde opslag of latere verbetering na een lage score.
- Accountwissel, verwijdering, ontbrekende JavaScript/toegang tot tijdelijke
  opslag, CSRF, foutieve of gemanipuleerde meetgegevens.

## Requirements

### Functional Requirements

- **FR-001**: Beoordeel nieuwe routepogingen op 90% ongeronde nauwkeurigheid.
  Bewaar de grens als expliciete voorlopige beleidskeuze, geen beheersingsnorm.
- **FR-002**: Laat na eerste gemiste doel eerst één complete herkansing doen;
  na tweede gemiste doel is bewust verder kiezen toegestaan.
- **FR-003**: Houd stoppen en vrije herhaalinhoud beschikbaar. Vermijd
  beschaming, tijdsdruk en eindeloze blokkades.
- **FR-004**: Onderscheid geoefend, doel gehaald en nog oefenen in resultaat,
  routeoverzicht en eigen voortgang. Geef een praktische terugkeer naar
  opdrachten waarvan het doel nog niet gehaald is.
- **FR-005**: Behoud oude gegevens, sterren en toegang; geen retroactieve
  verplichting. Eerder geoefend is niet automatisch nieuw doel gehaald.
- **FR-006**: Geef langere eindteksten een afzonderlijk persoonlijk tempodoel
  volgens de meetregels in [evidence.md](evidence.md).
- **FR-007**: Houd de 1–5 sterren en beker voor nauwkeurigheid ongewijzigd,
  zonder impliciete snelheids- of diplomabelofte.
- **FR-008**: Een opslagretry of dubbele actie mag geen extra oefenpoging,
  voortgang, referentiepunt of herkansingsvrijstelling veroorzaken.
- **FR-009**: Geef dezelfde resultaatbeoordeling voor gast en account, met
  tijdelijk gastgedrag en duurzame eigen accountvoortgang duidelijk onderscheiden.
- **FR-010**: Verzamel geen leeftijd, ruwe tekst of per-toetsprofiel. Hergebruik
  bestaande geaggregeerde meetgegevens voor het persoonlijke tempo.
- **FR-011**: Lever gerichte logica-, opslag-, migratie- en browsercontroles,
  documentatie voor de update, en publiceer alleen bedoelde bronwijzigingen.

### Key Entities

- **Poging**: complete unieke oefening met bestaande tellers/tijd en herkenbaar
  oud of nieuw beoordelingsbeleid.
- **Oefendoelstatus**: nog niet beoordeeld, doel gehaald, herhaling vereist,
  of bewust verder met later nog oefenen.
- **Bewuste vervolgkeuze**: eigen keuze na de vereiste tweede complete poging,
  geen bewijs van beheersing.
- **Temporeferentie**: vorige eigen geschikte poging op dezelfde lange tekst.

## Success Criteria

### Measurable Outcomes

- **SC-001**: Bij een nieuwe eerste lage routepoging biedt de begeleide route
  geen directe doorstroom; na één complete herkansing kan de gebruiker bewust
  verder. Een nauwkeurige poging laat direct doorstroom toe.
- **SC-002**: Oude accounts behouden alle pogingen, sterren en eerder verkregen
  toegang. Nieuwe statuslabels weerspiegelen alleen daadwerkelijk bekende resultaten.
- **SC-003**: Duplicaten/opslagretries veranderen het aantal unieke pogingen,
  herkansingsstatus en temporeferentie niet.
- **SC-004**: Alleen eigen geschikte pogingen op dezelfde lange tekst bepalen
  het tempodoel. Pauzetijd en foutieve aanslagen leveren geen tempowinst op.
- **SC-005**: Dezelfde afgeronde poging houdt dezelfde sterren bij verschillende
  snelheden; een gemist tempodoel veroorzaakt geen blokkade.
- **SC-006**: Beide gekozen gedragsregels zijn met account én als gast via
  toetsenbord bruikbaar, ook op smal scherm en met verminderde beweging.
- **SC-007**: De update is gepubliceerd met behoud van gegevens en duidelijke
  uitleg over voorlopig beleid en ontbrekende didactische validatie.

## Assumptions

- De eigenaar koos expliciet de tussenvorm en een apart persoonlijk tempodoel.
  Hiermee wordt het eerdere "altijd direct door" bewust vervangen; algemene
  vrije herhaalinhoud en stoppen blijven behouden.
- Geen nieuw ouderdashboard, accountrol, moeilijkheidsschuif of per-toetsadaptatie.
  Het voorlopige doel is centraal onderhoudbaar; verdere instellingen vragen
  eerst praktijkervaring en vallen buiten deze wijziging.
- Een mislukte opslag is geen geldige bewaarde tweede poging. Gasten hebben
  alleen begeleiding binnen hun eigen tab, geen betrouwbaar hervatten op
  een ander apparaat of in een nieuwe sessie.
- De technische uitkomst is geen garantie van leereffect. De gebruiker test
  met zijn zoon; er wordt geen formele toestemming of wetenschappelijke
  kindvalidatie namens hem verondersteld.
