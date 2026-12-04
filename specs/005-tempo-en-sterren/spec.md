# Feature Specification: Tempo oefenen en sterren op de route

**Created**: 2026-12-04
**Status**: Gekozen productaanpassing; voorlopig didactisch beleid
**Input**: Herkansen moet de standaardactie blijven; toon sterren per oefening
in het overzicht; snelheid moet ook in gewone oefeningen geoefend worden.
De eigenaar kiest tempodoelen bij mix-, herhaal- en toepassingsoefeningen,
en daar pas verder als zowel nauwkeurigheid als tempo gehaald zijn.

## User Scenarios & Testing

### User Story 1 - Nauwkeurig en vlot oefenen (Priority: P1)

Een kind krijgt bij gewone routeoefeningen een zichtbaar, oplopend tempodoel.
Alleen kennismaken met nieuwe toetsen blijft zonder tempo-eis.

**Why this priority**: De eerdere versie kon door de gewone route gaan zonder
ooit snelheid te oefenen.
**Independent Test**: Dezelfde nieuwe mixopdracht langzaam nauwkeurig, snel
onnauwkeurig en daarna snel nauwkeurig afronden.

**Acceptance Scenarios**:
1. Voor een routeopdracht zonder introductie van nieuwe toetsen ziet het kind
   het nauwkeurigheidsdoel van 90% en het tempodoel voor de module.
2. De doelen per module zijn 5, 8, 10, 12, 15 en 20 gestandaardiseerde woorden
   per minuut. Dit zijn voorlopige oefendoelen, geen leeftijdsnormen.
3. Beide doelen moeten in dezelfde complete poging gehaald zijn. Een eerdere
   nauwkeurige langzame en een latere onnauwkeurige snelle poging combineren niet.
4. Bij een gemist doel is opnieuw proberen de eerste en opvallendste oefenactie.
   De volgende routestap blijft dicht, ook na twee of meer pogingen.
   Er is voor deze opdrachten geen knop om het doel over te slaan.
5. Feedback maakt onderscheid tussen te veel fouten, tempo nog niet gehaald
   en beide nog niet gehaald. Nauwkeurigheid krijgt voorrang boven haastwerk.
6. Een nieuwe-toetsopdracht heeft alleen het nauwkeurigheidsdoel. Daar blijft
   de regel uit 004 gelden: na een eerste lage poging eenmaal herkansen,
   daarna bewust verder mogelijk.
7. Pauzeren, stoppen, eerdere oefeningen en vrije oefeninhoud blijven bereikbaar.
   Er komt geen live aftelklok, ranglijst of verplicht doorspelen.
8. Eén nieuwe complete geslaagde poging opent de doorgang. Opnieuw opslaan is
   geen nieuwe poging. Een latere vrijwillige lagere score neemt dit niet af.

### User Story 2 - Mijn sterren op de oefenkaart (Priority: P1)

Een kind ziet in het oefeningenoverzicht wat het al heeft verdiend.

**Why this priority**: De route moet behaalde beloningen zichtbaar maken
zonder elke oefening te openen.
**Independent Test**: Twee pogingen met verschillende scores bewaren en de
route, losse oefeningen en herhaalplek opnieuw openen.

**Acceptance Scenarios**:
1. Elke oefening toont na een bewaarde poging de beste behaalde 1–5 sterren;
   een volgende lagere poging verlaagt die beloning niet.
2. Vijf sterren tonen ook een kleine beker. Nog niet geoefend is herkenbaar
   als nog niet geoefend, niet als een mislukte poging met nul sterren.
3. De weergave geldt voor routeopdrachten, de zes losse proefoefeningen,
   vrije herhaalteksten en lange teksten in hun bestaande overzichten.
4. Sterren blijven beloningen voor nauwkeurigheid volgens de bestaande
   grenzen. Een volle sterrenrij betekent niet dat het tempodoel gehaald is.
   De afzonderlijke doelstatus blijft zichtbaar.
5. Alleen eigen scores zijn zichtbaar. Een gast ziet vanaf deze update
   behaalde beloningen alleen zolang het huidige tabblad ze onthoudt.
   Geen verzonnen sterren voor oudere gastgegevens zonder sterrenscore.
6. De sterren en beker zijn begrijpelijk zonder kleur en bruikbaar voor
   schermlezers; de kaarten blijven leesbaar op smal scherm.

### User Story 3 - Herkansen is de standaardroute (Priority: P1)

Een kind dat opnieuw moet of kan oefenen krijgt niet eerst een uitnodiging
om het moeilijke deel over te slaan.

**Why this priority**: Alleen een opvallende knop onder een eerdere
overslaankeuze stuurt lees- en toetsenbordgebruikers nog onvoldoende.
**Independent Test**: Na een gemist doel de volgorde en nadruk van de
oefenacties met het toetsenbord controleren.

**Acceptance Scenarios**:
1. Opnieuw proberen staat vóór een eventuele bewuste vervolgkeuze, zowel
   visueel als in de lees- en toetsenbordvolgorde.
2. Ook na de tweede lage poging op een nieuwe-toetsopdracht blijft herkansen
   primair; bewust verder is een ondergeschikte, expliciete actie.
3. Er is geen automatische navigatie of onbedoelde vervolgactie via Enter.
   Toegankelijke resultaatfocus en de mogelijkheid om te stoppen blijven behouden.

### User Story 4 - Eerlijke overgang en tijdelijk gastgebruik (Priority: P2)

Bestaande leerlingen verliezen geen resultaten of eerder verkregen toegang,
maar oude nauwkeurigheidspogingen worden geen nieuwe gecombineerde doelen.

**Why this priority**: De eigenaar gebruikt de cursus al; nieuw beleid mag
historie en voortgang niet stilzwijgend herschrijven.
**Independent Test**: Oude resultaten laden, een nieuwe doelpoging doen,
gastpagina herladen en een andere gebruiker aanmelden.

**Acceptance Scenarios**:
1. Oude sterren, bekers, pogingen en toegang blijven behouden. Een oude
   nauwkeurigheidsbeoordeling wordt bij een tempo-opdracht niet automatisch
   een gehaald gecombineerd doel.
2. Het nieuwe strikte gedrag geldt voor nieuwe voortgang op nog niet eerder
   vrijgegeven routeopdrachten. Een nog open herkansing uit 004 is geen
   eerder vrijgegeven opdracht en wordt dus niet onterecht vrijgesteld.
3. Bij een openstaand strikt doel omzeilen latere routekaarten of rechtstreekse
   links het niet. Binnen de gasttab geldt hetzelfde begeleidingsgedrag;
   nieuwe tabs zijn geen betrouwbare beveiligingsgrens.
4. Gasten bewaren alleen minimale tijdelijke doel- en sterrenstatus in hun
   tabblad. Geen nieuwe serveropslag of ruwe tekst; beperkingen van
   uitgeschakelde opslag blijven expliciet zichtbaar.
5. Vrije herhaalteksten, losse samples en de bestaande persoonlijke tempo-
   uitdaging op lange teksten blijven vrij. De strikte doorgangseis geldt
   voor de route, niet voor het kiezen van vrije oefeninhoud.

### Edge Cases

- Net onder het tempo dat afgerond gelijk lijkt aan het doel; exact gelijk.
- Goede nauwkeurigheid maar onvoldoende tempo, en omgekeerd.
- Een kort routefragment dat minder dan 20 seconden duurt: de meetgrenzen
  voor lange persoonlijke eindteksten blokkeren de gewone route niet.
- Meerdere lage pogingen, dubbele opslag, verloren of vertraagde antwoorden,
  herstart en twee tabbladen.
- Laatste opdracht van een moment, module en gehele route.
- Oude succesvolle, oude bewust overgeslagen en nog openstaande 004-pogingen.
- Hogere sterren bij een nog open tempodoel; latere lagere vrijwillige poging.
- Uitgeschakelde of beschadigde gastopslag; accountwissel; kleine schermen.

## Requirements

### Functional Requirements

- **FR-001**: Alleen routeopdrachten die geen nieuwe toetsen introduceren
  krijgen het verplichte moduletempo naast 90% ongeronde nauwkeurigheid.
- **FR-002**: Beide doelen moeten in dezelfde poging gehaald worden; tempo
  vergelijkt ongeronde actieve typesnelheid met het doel.
- **FR-003**: Een gemist gecombineerd doel houdt de begeleide doorgang dicht,
  zonder overslaan na meerdere pogingen; stoppen en vrij oefenen blijven open.
- **FR-004**: Nieuwe-toetsopdrachten behouden de begrensde herkansing uit 004.
- **FR-005**: Herkansen is de eerste en primaire oefenactie zolang een doel
  openstaat, inclusief de mildere keuze na twee introductiepogingen.
- **FR-006**: Toon per oefening de beste eigen nauwkeurigheidssterren en een
  beker bij vijf; behoud aparte labels voor doel en eerder geoefend.
- **FR-007**: Behoud historische gegevens en toegang zonder nieuwe
  gecombineerde beheersing te suggereren.
- **FR-008**: Account- en gastbeoordeling gebruiken dezelfde doelen; de
  beperking tot tijdelijke gasttabbegeleiding blijft duidelijk.
- **FR-009**: Behoud idempotente opslag, stabiele persoonlijke eindtekst-
  referenties, foutmeldingen en bescherming tegen verouderde antwoorden.
- **FR-010**: Werk uitleg, privacy en documentatie bij; benoem het
  voorlopige beleid en de afweging van strikte doelen tegenover frustratie.

### Key Entities

- **Route-oefendoel**: nauwkeurigheid, eventueel moduletempo en doorgangsregel.
- **Poging met beoordelingsbeleid**: meetgegevens en onderscheid tussen oude
  nauwkeurigheidsbeoordeling en nieuwe gecombineerde beoordeling.
- **Beste beloning**: hoogste eigen sterrenresultaat per oefening, geen
  onafhankelijke snelheids- of beheersingsclaim.
- **Gasttabstatus**: tijdelijke voortgang en beste sterren zonder account.

## Success Criteria

### Measurable Outcomes

- **SC-001**: Elke niet-introductieopdracht toont vooraf het moduletempo;
  alleen een gezamenlijke doelpoging geeft nieuwe doorgang.
- **SC-002**: Twee of meer mislukte gecombineerde pogingen openen geen
  overslaankeuze. Twee lage nieuwe-toetspogingen houden die mogelijkheid wel.
- **SC-003**: Alle oefenkaarten tonen de juiste beste eigen sterren,
  inclusief na een lagere herhaling, zonder andermans scores te tonen.
- **SC-004**: Bij een gemist doel staat herkansen vóór een eventuele
  vervolgkeuze in zowel presentatie als toetsenbordvolgorde.
- **SC-005**: Bestaande resultaten en vrijgegeven stappen blijven behouden;
  eerder behaalde nauwkeurigheid wordt geen verzonnen tempoprestatie.
- **SC-006**: Opslagretries, pauzes en vertraagde antwoorden leveren geen
  valse poging, tempowinst of vrijstelling op.

## Assumptions

- De eigenaar koos expliciet voor strikte doorgang bij oefening met bekende
  toetsen, ondanks het eerder gekozen begrensde beleid. Alleen daar wordt
  004 vervangen; nieuwe toetsen behouden het mildere beleid.
- De modulerij 5/8/10/12/15/20 is een voorlopige ontwerpkeuze. Evalueer met
  het kind of herhaling helpt of tot vastlopen leidt. Geen universele norm
  of bewezen geschiktheid voor alle kinderen van 8–10 jaar.
- De bestaande inhoud en volgorde blijven gelijk. Geen ouderdashboard,
  nieuwe curriculumteksten, ranglijsten of leeftijdsregistratie.
- Bestaande toegang blijft behouden; dit is geen reset of herexamen van
  eerdere leerlingen. De nieuwe strikte regel vervangt geen accountbeveiliging.
