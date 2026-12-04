# Feature Specification: Leerlijn en eerste startmodule

**Created**: 2026-11-29
**Status**: Afgebakende module voor een leerproef; geen gevalideerde cursus
**Input**: "Ga je gang. Moet dat met specify? Bouwen moet je overigens doen met
sonnet 5.5." Opdracht: cursusopbouw vastleggen, een complete startmodule bouwen
en een kleine gebruiksproef voorbereiden. De goedgekeurde vormgeving behouden.

> **Aanvulling (spec 004):** de regel dat een score of tijd nooit een volgende opdracht blokkeert is voor
> routestappen begrensd aangepast door `specs/004-begeleide-voortgang`: één verplichte herkansing na een eerste
> lage poging, daarna een bewuste keuze van het kind. Herhaalplek, eindteksten en stoppen blijven vrij.

## User Scenarios & Testing

### User Story 1 - Begrijpen en beginnen (Priority: P1)

Een kind krijgt een herkenbare startplek met een korte uitleg over toetsen en
vingers. Het doorloopt een samenhangend oefenmoment met enkele kleine opdrachten,
in plaats van zelf uit zes ongerelateerde voorbeelden te moeten kiezen.

**Why this priority**: De eerdere mislukte poging miste samenhang, begrijpelijke
instructies en zinvolle oefeninhoud.

**Independent Test**: Zonder account de eerste startopdracht openen, de
vingeruitleg bekijken, de opdracht afronden en verdergaan binnen hetzelfde moment.

**Acceptance Scenarios**:
1. De beginpagina maakt de startmodule de hoofdroute. Een moduleoverzicht toont
   de zes oefenmomenten, hun doelen en hun status. Latere modules zijn duidelijk
   als nog niet beschikbaar gemarkeerd, niet als ontgrendelbare beloning.
2. De eerste opdracht introduceert uitsluitend f, j en spatie. Letterposities
   en de bijbehorende vingers worden zowel visueel als in woorden uitgelegd.
3. Elke opdracht heeft een kort leerdoel en uitsluitend eerder of in die
   opdracht geïntroduceerde typetekens. Toetsreeksen heten vingeroefeningen,
   geen woorden of zinnen.
4. Bij woorden en zinnen zijn de teksten begrijpelijk Nederlands, zonder
   onverwachte hoofdletters, leestekens of nog niet aangeleerde toetsen.

### User Story 2 - Herhalen zonder haast (Priority: P1)

Een kind oefent bekende toetsen opnieuw, leert kleine nieuwe delen en kan
stoppen, herhalen of verdergaan. Het hoeft geen vijf sterren te verdienen om
verder te mogen.

**Why this priority**: Gespreide herhaling en prettige belasting moeten
werkelijk geprobeerd kunnen worden; een korte demonstratie is onvoldoende.

**Independent Test**: Twee opeenvolgende oefenmomenten openen, het terugkomen
van eerdere toetsen controleren en na een lage score vrijwillig herhalen of
verdergaan.

**Acceptance Scenarios**:
1. Vanaf het tweede moment begint ieder moment met een herhaling van eerder
   geïntroduceerde toetsen; die warming-up vraagt nog geen nieuwe toetsen.
2. Er zijn zes oefenmomenten met elk vier doelgerichte opdrachten. Het kind
   wordt uitgenodigd deze over verschillende dagen te verdelen. Er is geen
   verplichte dagindeling, minimumtijd, tijdslot, afteller of verloren reeks.
3. Na de laatste opdracht van een moment is stoppen voor nu een duidelijke
   keuze. Verdergaan en opnieuw oefenen blijven mogelijk.
4. De huidige sterren en beker blijven aanmoediging per opdracht. Een lage
   score blokkeert geen inhoud; vijf sterren heten geen bewijs van beheersing.
5. Pauze, foutcorrectie en opnieuw beginnen blijven werken. Een optionele
   toets-/vingerhulp kan tijdens het oefenen worden bekeken zonder dat deze
   onnodig alle aandacht vraagt.

### User Story 3 - Een volgende keer verder (Priority: P2)

Een gebruiker met een bevestigd account ziet welke opdrachten al geoefend zijn
en kan na een volgend bezoek verder bij een nog niet afgeronde opdracht.

**Why this priority**: De module is bedoeld voor meer dan één bezoek, zonder
extra persoonsgegevens te verzamelen.

**Independent Test**: Een opdracht bewaren, opnieuw aanmelden en hervatten;
dit herhalen nadat opdrachten buiten de voorgestelde volgorde zijn gedaan.

**Acceptance Scenarios**:
1. Een bewaarde afgeronde opdracht telt als geoefend, ongeacht sterren. De
   aanbevolen vervolgstap is de eerste nog niet geoefende opdracht in de module.
2. Dezelfde opdracht herhalen verhoogt het aantal unieke afgeronde opdrachten
   niet. Een losse proefoefening telt niet mee voor deze module.
3. Een rechtstreeks geopende late opdracht markeert eerdere opdrachten niet
   als geoefend. Alleen als alle moduleopdrachten werkelijk bewaard zijn mag
   het overzicht "startmodule geoefend" zeggen, nooit "je kunt nu blind typen".
4. Een gast kan elke opdracht doen en via de vervolgknoppen doorlopen. Er
   wordt duidelijk gezegd dat gastvoortgang bij een volgend bezoek niet
   bekend is. Er wordt geen account of opslag opgedrongen.
5. Bij een opslagfout verschijnt geen voortgangssucces. De bestaande
   foutmelding en mogelijkheid opnieuw op te slaan blijven beschikbaar.
6. Bij terugkeer kan het kind eerst een eerdere warming-up doen. Eigen
   resultaten en modulevoortgang zijn nooit zichtbaar voor andere gebruikers.

### User Story 4 - Een veilige gebruiksproef voorbereiden (Priority: P3)

De initiatiefnemer krijgt een concrete observatiehandleiding om de eerste
module met enkele kinderen te proberen, met duidelijke grenzen aan conclusies.

**Why this priority**: Technisch werkende opdrachten bewijzen niet dat de
uitleg begrijpelijk of de belasting passend is.

**Independent Test**: Een begeleider kan uit de handleiding afleiden wat vooraf
geregeld moet zijn, welke taken worden geobserveerd en wanneer te stoppen.

**Acceptance Scenarios**:
1. De handleiding noemt geïnformeerde ouderlijke toestemming waar nodig,
   instemming van het kind, een afgeschermde omgeving en vrij mogen stoppen.
2. Begrip van de vingeruitleg, zelfstandig verdergaan, noodzaak van hulp,
   ongemak en plezier zijn observeerbare vragen met vooraf beschreven
   vervolgbeslissingen. Er wordt niets verzonnen over uitgevoerde kindtests.
3. De leerlijn beschrijft de volgende modules als voorstel. Onbewezen
   toetsvolgorde, oefenomvang en intervallen worden als hypotheses benoemd.

### Edge Cases

- Een toetsenbord wijkt af van het getoonde schematische stukje: hulp van een
  begeleider vragen in plaats van doen alsof alle indelingen ondersteund zijn.
- Een kind heeft moeite met vingers of lezen: ondersteuning is een hulpmiddel,
  geen diagnose, behandeling of reden voor een lagere beoordeling.
- Rechtstreeks een late opdracht openen, herhalen of alle opdrachten afronden.
- Geen account, onbevestigd account, opslagfout of resultaat van een ander.
- Oude opgeslagen proefoefeningen blijven bereikbaar en behouden hun betekenis.
- Onbekende module/opdracht en een niet-beschikbare toekomstige module.
- Kleine schermen, toetsenbordnavigatie en voorkeur voor minder beweging.

## Requirements

### Functional Requirements

- **FR-001**: Leg een voorlopige leerlijn voor de hele cursus vast, met
  toetsopbouw, herhaling, leesbelasting en grenzen van het bewijs. Bouw nu
  uitsluitend de eerste module, niet de gehele roadmap.
- **FR-002**: Bied de startmodule "Thuis bij de toetsen" aan met zes
  oefenmomenten van elk vier kleine opdrachten volgens [curriculum.md](curriculum.md).
  Deze omvang is een bouwafbakening, geen bewezen benodigde oefendosis.
- **FR-003**: Introduceer achtereenvolgens f/j/spatie, d/k, s/l, een moment
  zonder nieuwe toetsen, e/i, en herhaling met woorden en korte zinnen.
- **FR-004**: Beschrijf de gebruikte vingers en de relatieve toetsposities
  correct, zonder alleen kleur te gebruiken. Geef tijdens oefenen
  optionele hulp voor de verwachte toets.
- **FR-005**: Controleer alle nieuwe typeteksten op toegestane toetsen,
  cumulatieve opbouw, begrijpelijke woorden/zinnen en doelgerichte variatie.
- **FR-006**: Maak herhaling over meerdere bezoeken mogelijk en moedig spreiding
  aan, zonder tijdsdwang of een gegarandeerde cursusduur.
- **FR-007**: Behoud de nieuwe mascotte, rustige vormgeving, sterren, beker,
  uitklapbare cijfers, pauze en positieve foutfeedback.
- **FR-008**: Toon eigen bewaarde modulevoortgang en een begrijpelijk voorstel
  om verder te gaan, gebaseerd op unieke werkelijk afgeronde opdrachten.
- **FR-009**: Houd gastgebruik zonder bewaarde persoonlijke voortgang mogelijk.
  Behoud oude oefeningen, hun links en opgeslagen resultaten.
- **FR-010**: Toon resultaten nooit als bewezen beheersing. Behoud herhalen,
  stoppen en vrij kiezen; geen scorepoort of ranglijst.
- **FR-011**: Hergebruik alleen de al noodzakelijke gegevens over
  oefenafrondingen; geen leeftijd, vingerregistratie, getypte tekst of nieuwe
  onderzoeksgegevens automatisch verzamelen.
- **FR-012**: Lever een bruikbare observatiehandleiding en houd de status
  prototype totdat kindvalidatie en privacybeoordeling daadwerkelijk zijn gedaan.

### Key Entities

- **Leerlijn**: voorlopige modules, doelen, toetsopbouw en bouwstatus.
- **Module**: een geordende verzameling oefenmomenten met een begrensd leerdoel.
- **Oefenmoment**: warming-up, instructie, gerichte oefening en afronding.
- **Opdracht**: leerdoel, typetekst, bekende/nieuwe toetsen en vingeruitleg.
- **Modulevoortgang**: eigen unieke afgeronde opdrachten en een vervolgsuggestie.

## Success Criteria

### Measurable Outcomes

- **SC-001**: Alle 24 moduleopdrachten zijn zonder account bereikbaar en hebben
  een beschreven doel. Geen enkele typetekst vereist nog niet geïntroduceerde toetsen.
- **SC-002**: Alle vijf momenten na het eerste beginnen met een herhaling die
  uitsluitend op al geïntroduceerde toetsen berust.
- **SC-003**: Vanaf iedere afronding zijn herhalen, stoppen en een begrijpelijke
  vervolgstap bereikbaar. Er is geen score of tijd die de volgende opdracht blokkeert.
- **SC-004**: Na opnieuw aanmelden klopt het aantal unieke geoefende opdrachten,
  ook na herhalen en oefenen buiten de volgorde; gegevens van anderen tellen niet mee.
- **SC-005**: Alle zes oorspronkelijke proeflessen en hun bewaarde resultaten
  blijven toegankelijk, apart van de nieuwe module.
- **SC-006**: Toets- en vingerhulp zijn met toetsenbord bereikbaar en in woorden
  begrijpelijk zonder kleur te hoeven onderscheiden.
- **SC-007**: Voor kinddeelname ligt er een handleiding met observatietaken,
  stopcriteria, privacyvoorwaarden en beslisregels. Uitvoering en uitkomsten
  van de gebruiksproef zijn uitdrukkelijk nog niet als voltooid aangemerkt.

## Assumptions

- De bestaande onderzoeksbasis wordt gebruikt; geen nieuwe algemene
  assessmentronde. De huidige opdracht autoriseert een uitgebreid prototype,
  niet een onderbouwde claim van effectiviteit of publieke vrijgave.
- De startmodule gebruikt bewust het gemeenschappelijke toetsenbordgedeelte
  s/d/f, j/k/l en e/i. Het schema is geen volledig toetsenbord en belooft geen
  ondersteuning voor afwijkende of alternatieve indelingen.
- De concrete volgorde en 24 opdrachten zijn redactionele ontwerpkeuzes.
  Korte inhoud is eenvoudig herhaalbaar; nooit wordt gesuggereerd dat één
  doorloop, zes momenten of vijf sterren genoeg is om blind te leren typen.
- Een afgeronde opdracht betekent uitsluitend "geoefend". Beheersingsnormen,
  adaptieve planning en verschillen per leesniveau wachten op nadere toetsing.
- Geen nieuwe dependencies, accountsoorten, scoremethode, dataverzameling of
  platformwissel nodig. Bouwen gebeurt met Sonnet 5.5, zoals gevraagd.
