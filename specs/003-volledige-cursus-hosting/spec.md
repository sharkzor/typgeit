# Feature Specification: Volledige QWERTY-oefenroute en thuis hosten

**Created**: 2026-11-29
**Status**: Functioneel uitbouwen; didactische validatie blijft open
**Input**: Gebruiker vraagt alles af te bouwen via Specify met Sonnet 5.5,
daarna te pushen naar de repository om thuis te hosten. Gebruiker heeft QWERTY
gekozen en heeft zelf al een reverse proxy; geen tweede proxy toevoegen.

> **Aanvulling (spec 004):** de regel dat een score of tijd nooit een volgende opdracht blokkeert is voor
> routestappen begrensd aangepast door `specs/004-begeleide-voortgang`: één verplichte herkansing na een eerste
> lage poging, daarna een bewuste keuze van het kind. Herhaalplek, eindteksten en stoppen blijven vrij.

## User Scenarios & Testing

### User Story 1 - De volledige toetsopbouw volgen (Priority: P1)

Een kind kan na de startmodule verder met de overige letters, hoofdletters,
leestekens en cijfers, in een samenhangende Nederlandstalige oefenroute.

**Why this priority**: De eerste 24 opdrachten zijn slechts een begin. De
gebruiker wil nu de resterende eerder voorgestelde modules daadwerkelijk bouwen.

**Independent Test**: Vanuit de bestaande startmodule alle zes modules en hun
opdrachten bereiken; elke nieuwe toets heeft passende uitleg en toegestane
typeteksten.

**Acceptance Scenarios**:
1. Alle zes modules uit de leerlijn zijn bruikbaar, geen roadmap-plaatsaanduidingen
   of niet-werkende ontgrendelingen.
2. De bestaande startmodule blijft inhoudelijk en qua links herkenbaar. Nieuwe
   modules voegen de overige letters, hoofdletters, punt, komma, vraagteken,
   uitroepteken en cijfers 0–9 toe.
3. Ieder nieuw oefenmoment begint met herhaling van eerder geïntroduceerde
   inhoud en legt nieuwe toetsen en vingers uit voordat die nodig zijn.
4. Woorden en zinnen zijn handmatig samengestelde begrijpelijke Nederlandse
   teksten, niet willekeurige letterreeksen vermomd als taal.
5. Toets- en vingeruitleg zijn afgestemd op QWERTY. Afwijkende indelingen
   worden niet stilzwijgend als ondersteund voorgesteld.

### User Story 2 - Blijven oefenen na een eerste doorloop (Priority: P1)

Een kind vindt een herhaalplek met gevarieerde teksten die bekende toetsen
opnieuw combineren, ook nadat het alle introductieopdrachten heeft gedaan.

**Why this priority**: Een eindig aantal korte opdrachten is geen garantie
voor vloeiend typen; oefenen moet niet ophouden bij een gevulde voortgangsbalk.

**Independent Test**: Een module afronden en verschillende herhaalteksten van
die module openen; daarna gemengde langere teksten van de volledige route.

**Acceptance Scenarios**:
1. Per module zijn meerdere verschillende, doelgerichte herhaalteksten
   beschikbaar, beperkt tot de toetsen die tot dat punt bekend zijn.
2. Aan het einde zijn samenhangende, langere oefenteksten met verschillende
   onderwerpen beschikbaar, zonder tijdslimiet of maximum aantal pogingen.
3. Hernieuwde bezoeken bieden eerder materiaal naast nieuwe inhoud aan.
   Stoppen, herhalen en vrij kiezen blijven mogelijk zonder scorepoort,
   kalenderverplichting of dagelijkse reeks.
4. Herhaalopdrachten zijn herkenbaar apart van de introductieroute. Herhalen
   telt niet ten onrechte als het voltooien van nieuwe introductieopdrachten.
5. De route afronden heet "geoefend", niet "blind typen geleerd". Sterren en
   bekers blijven een beloning per poging, niet een diploma of beheersingsnorm.

### User Story 3 - Eigen voortgang over de hele cursus (Priority: P2)

Een gebruiker met een bevestigd account hervat in de volledige route en ziet
de geoefende opdrachten per module; een gast kan alle inhoud vrij proberen.

**Why this priority**: De uitgebreide route vraagt meer dan één bezoek en
mag eerdere resultaten niet verliezen.

**Independent Test**: Modulegrenzen oversteken, opnieuw aanmelden, buiten de
volgorde oefenen en herhalen; een tweede gebruiker ziet geen gedeelde voortgang.

**Acceptance Scenarios**:
1. De vervolgsuggestie verwijst naar de eerste nog niet geoefende
   introductieopdracht in de volledige route.
2. Voortgang telt unieke bewaarde opdrachten per module. Oude samples,
   herhaalteksten en dubbel gespeelde opdrachten vullen de route niet onterecht.
3. Alleen alle werkelijk bewaarde introductieopdrachten kunnen de gehele
   route als geoefend markeren. Een rechtstreeks geopende eindopdracht niet.
4. Bestaande resultaten, accounts, verwijdering, bevestigingsmails, foutmeldingen,
   sterren, pauze en de goedgekeurde vormgeving blijven werken.
5. Gasten krijgen geen misleidende belofte over hervatten of bewaren.
   Er wordt geen nieuwe persoonlijke onderzoeksinformatie verzameld.

### User Story 4 - Via het eigen domein thuis hosten (Priority: P1)

De beheerder haalt de toepassing uit de repository, configureert het eigen
domein en de mailvoorziening en sluit de toepassing aan op de al aanwezige proxy.

**Why this priority**: De gebruiker wil de uitgewerkte versie zelf thuis draaien.

**Independent Test**: Een schone installatie configureren, de toepassing
starten en via doorgestuurde beveiligde verzoeken aanmelden, formulieren
versturen en statische bestanden ophalen.

**Acceptance Scenarios**:
1. De beheerder hoeft geen tweede proxy te installeren. De handleiding
   legt aansluiting op de bestaande proxy uit.
2. Bevestigingslinks gebruiken het eigen beveiligde domein. Aanmelden en
   formulieren werken zonder omleidingslus of onterecht geweigerde herkomst.
3. De configuratie maakt onderscheid tussen de toepassing bereiken vanaf
   dezelfde host en vanaf een proxy in een andere container of op een ander
   apparaat. Er wordt niet ten onrechte naar de eigen proxycontainer verwezen.
4. Geheimen, lokale gebruikersgegevens en configuratieback-ups komen niet
   in de repository of distributie terecht.
5. Een normale herstart of update behoudt de resultaten. Back-up en herstel
   worden praktisch beschreven en waar lokaal mogelijk gecontroleerd.
6. De gebruiker ontvangt een geverifieerde repositoryversie, zonder dat de
   assistent zelf het thuisdomein publiceert, mailcredentials verzint of
   juridische of didactische vrijgave claimt.

### Edge Cases

- Hoofdletters vóór Shift-uitleg, typeteksten met nog niet aangeleerde toetsen,
  dubbele of veranderde opdrachtidentiteiten.
- De volledige route buiten volgorde doorlopen; oude resultaten en herhalingen.
- Lange oefenteksten op kleine schermen, focus en pauze bij tabbladwisseling.
- Verkeerd domein, onbetrouwbare doorgestuurde headers, onbereikbare proxyroute,
  mislukte mail, ontbrekende instellingen en opslagfouten.
- Herhaalde setup, bestaande geheime instellingen en back-ups, gelijktijdige
  lokale tests en de eigen ontwikkelserver.

## Requirements

### Functional Requirements

- **FR-001**: Maak alle zes voorgestelde modules daadwerkelijk beschikbaar met
  de toetsopbouw en inhoudsregels in [curriculum.md](curriculum.md).
- **FR-002**: Laat eerdere toetsen cumulatief terugkomen, met gerichte
  vingeroefeningen, herkenbare woorden en zinvolle teksten.
- **FR-003**: Bied passende QWERTY-vingerhulp voor alle aangeleerde letters,
  cijfers en leestekens; leg Shift met de andere hand uit.
- **FR-004**: Bied per module ten minste drie verschillende herhaalteksten,
  plus na de volledige introductieroute ten minste zes samenhangende
  oefenteksten van 150–500 tekens. De aantallen begrenzen het opgeleverde
  aanbod, niet de hoeveelheid oefening die voor beheersing nodig is.
- **FR-005**: Behoud vrij oefenen en rust nemen; geen scoreslot, tijdslimiet,
  verplicht daginterval of gegarandeerde eindvaardigheid.
- **FR-006**: Geef module- en cursusvoortgang uit unieke eigen afgeronde
  introductieopdrachten met een correcte vervolgsuggestie.
- **FR-007**: Behoud alle bestaande accounts, opdrachtlinks en resultaten,
  plus de goedgekeurde mascotte, sterren en vormgeving.
- **FR-008**: Bied een configureerbare hostaansluiting achter de bestaande
  proxy, met correcte domein-, beveiligings- en mailinstellingen.
- **FR-009**: Houd installatie en updates herhaalbaar, bewaak geheimen en
  gegevens en beschrijf back-up/herstel.
- **FR-010**: Lever de broncode, ontwerpdocumenten en hostinghandleiding op
  in de juiste repository, zonder echte geheimen, lokale databases of testuitvoer.
- **FR-011**: Maak het onderscheid tussen technisch hostbaar en bewezen
  geschikt voor kinderen zichtbaar. Geen verzonnen testuitkomsten,
  privacyverklaring namens een onbekende beheerder of effectiviteitsclaim.

### Key Entities

- **Cursusroute**: zes geordende modules en hun introductieopdrachten.
- **Module**: doelen, nieuwe toetsgroepen, herhaling en eigen voortgang.
- **Herhaalopdracht**: zelfstandig herhaalbaar materiaal bij bekende toetsen,
  apart van de introductievoortgang.
- **Poging**: bestaande eigen afrondingsgegevens, zonder vrije getypte tekst.
- **Hostconfiguratie**: domein, bereikbaarheid, mail en geheime instellingen.

## Success Criteria

### Measurable Outcomes

- **SC-001**: Alle 26 letters, de tien cijfers en de genoemde leestekens en
  hoofdletters worden geïntroduceerd en geoefend zonder ongeïntroduceerde toetsen.
- **SC-002**: Alle zes modules en hun herhaalplek zijn bereikbaar en iedere
  introductieopdracht heeft een leerdoel en begrijpelijke uitleg.
- **SC-003**: Het aanbod bevat minstens 18 moduleherhaalteksten en zes langere
  eindteksten; een gebruiker kan deze onbeperkt opnieuw openen.
- **SC-004**: Bewaarde voortgang blijft correct bij herhaling, overslaan,
  opnieuw aanmelden en wisselen van gebruiker; oude resultaten blijven zichtbaar.
- **SC-005**: Via de beveiligde proxyroute slagen aanmelden, een formulier
  versturen en het tonen van oefeninhoud zonder omleidingslus.
- **SC-006**: Na een gecontroleerde herstart blijven opgeslagen resultaten
  aanwezig; geen geheime configuratie of lokale gebruikersdatabase wordt gepubliceerd.
- **SC-007**: De geleverde repositoryversie is op afstand terug te vinden en
  bevat bruikbare installatie-instructies voor de gekozen aansluiting.

## Assumptions

- Gebruiker koos expliciet **QWERTY**. Ondersteuning van AZERTY, QWERTZ en
  andere indelingen valt buiten deze oplevering.
- De verdere toetsvolgorde en concrete hoeveelheid inhoud blijven
  ontwerpkeuzes, geen bewezen optimale methode. De eigenaar kiest nu bewust
  voor uitbouwen voordat de voorbereide kindproef wordt uitgevoerd.
- Bestaande concept-constitution en onderzoeksbeslissing worden niet als
  geratificeerd of positief herschreven. De beperking is zichtbaar in product
  en documentatie; publiek hosten is geen automatische vrijgave voor kinderdata.
- Eigen domein, DNS, certificaat, netwerk en SMTP-credentials worden later
  op de thuisserver door de beheerder ingesteld. Geen toegang tot die server
  of echte mail nodig om de code te bouwen en naar de repository te pushen.
- De actuele stack wordt hergebruikt; uitvoeringsdetails voor poort en proxy
  staan apart in [hosting-context.md](hosting-context.md). Geen nieuwe proxy toevoegen.
