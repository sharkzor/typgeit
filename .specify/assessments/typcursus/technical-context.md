# Typgeit: productwensen en technische uitgangspunten

- **Slug**: typcursus
- **Vastgelegd**: 2026-11-28
- **Bron**: wensen van de initiatiefnemer in het gesprek van 2026-11-28.
- **Status**: input voor latere specificatie en planning, geen uitgewerkt
  technisch ontwerp of bouwbesluit. Stackadvies is een voorstel.

## Waar deze informatie thuishoort

Dit document bewaart de wensen totdat de betreffende scope wordt gespecificeerd.
Het verandert niet automatisch de beperkte leerproef uit `concept.md` of de
beslissing in `decision.md`. Registratie en productiehosting zijn wensen voor
de uiteindelijke webapp, niet stilzwijgend extra werk voor de leerproef.

| Stap | Te verwerken input |
|------|--------------------|
| `/speckit-specify` | Registratie, e-mailbevestiging, bewaarde voortgang, toegankelijk gebruik, geitenthema en humor; het gewenste gedrag en de gebruikerservaring. |
| `/speckit-plan` | Linux-container op Ubuntu, SQLite, Pythonvoorkeur, frameworkkeuze, SMTP-configuratie, installatie en beheer; het technische ontwerp. |
| `/speckit-tasks` en `/speckit-implement` | De goedgekeurde keuzes omzetten in uitvoerbare taken en werkende software. |

Geef dit bestand expliciet mee als input aan specify en plan; het is een
aanvullende notitie, geen standaardartefact dat elke Spec Kit-stap automatisch
inleest. De constitution blijft bedoeld voor duurzame principes, niet voor
wisselende pakketversies of SMTP-instellingen.

## Wensen en randvoorwaarden van de initiatiefnemer

- **Naam en uitstraling**: de typcursus heet **typgeit**. Een herkenbaar
  geitenthema moet terugkomen in een moderne, humoristische webinterface.
- **Doelgroep en toegang**: de cursus blijft primair gericht op kinderen van
  8–10 jaar, maar registratie mag geen leeftijdsrestrictie hebben. Dat is
  geen wijziging naar een didactisch gevalideerde cursus voor alle leeftijden.
- **Accounts**: gebruikers kunnen zich registreren. E-mailbevestiging moet
  via een configureerbare SMTP-server kunnen worden verstuurd.
- **Voortgang**: voortgang moet bewaard kunnen worden. De initiële database is
  **SQLite**, zodat geen aparte databaseserver nodig is.
- **Uitvoering**: de webapp moet in een Linux-container kunnen draaien; de
  beoogde host draait **Ubuntu**. Dit bepaalt niet automatisch de distributie
  binnen de container.
- **Techniek**: Python heeft de voorkeur. Een alternatief mag worden aanbevolen
  als daarvoor een concrete betere afweging bestaat. Gebruik een modern,
  onderhouden framework.
- **Versies**: gebruik actuele versies, gecontroleerd bij officiële bronnen;
  ga niet uitsluitend uit van modelkennis.
- **Installatie**: een setupscript is gewenst om de installatie en configuratie
  op de doelserver te ondersteunen.
- **E-mailbeheer**: de initiatiefnemer zal op de doelserver Ziggo-SMTP-credentials
  opgeven. Werkelijke credentials horen niet in dit document, de repository
  of een containerimage.

## Voorlopig stackadvies

**Python + Django, met Django-templates, Tailwind CSS en waar nuttig HTMX.**
Voor registratie en e-mailverificatie is **django-allauth** een kandidaat.
Django past hier beter als eerste keuze dan een API-gerichte basis zoals
FastAPI: accounts, formulieren, databasebeheer en beheerfuncties sluiten aan
op het soort webapp, zonder dat eerst een losse frontend en API nodig zijn.
Dit is een afweging, geen claim dat Django voor ieder toekomstig spelonderdeel
de beste keuze is.

Directe verwerking van toetsaanslagen en typefeedback hoort in de browser,
met een gericht stuk JavaScript of TypeScript, niet met een serververzoek voor
elke toetsaanslag. HTMX kan andere scherminteracties vereenvoudigen. Python
blijft daarmee de hoofdtaal, maar de webinterface wordt niet uitsluitend Python.

Een apart React-/Vue-frontend is nu niet vanzelfsprekend nodig. Als later
complexe interactieve spellen centraal blijken te staan, kan dat besluit
worden heroverwogen. Een modern framework garandeert geen moderne uitstraling:
visueel ontwerp, leesbaarheid, toegankelijkheid en kindvalidatie blijven nodig.

### Actuele versies: gecontroleerd op 2026-11-28

Dit zijn momentopnamen uit officiële releasebronnen, geen reeds geïnstalleerde
of gezamenlijk geteste dependencies.

| Onderdeel | Aangetroffen actuele stabiele versie | Bron |
|-----------|-------------------------------------|------|
| Python | 3.15.2 | [Python downloads](https://www.python.org/downloads/) |
| Django | 6.1.3 | [Django downloads](https://www.djangoproject.com/download/) |
| django-allauth | 65.23.0 | [PyPI-project](https://pypi.org/project/django-allauth/) |
| HTMX | 4.0.2 | [Officiële release](https://github.com/bigskysoftware/htmx/releases/tag/v4.0.2) |
| Tailwind CSS | 4.3.5 | [Officiële release](https://github.com/tailwindlabs/tailwindcss/releases/tag/v4.3.5) |
| SQLite | 3.54.1 | [SQLite downloads](https://www.sqlite.org/download.html) |

De [Django-compatibiliteitstabel](https://docs.djangoproject.com/en/6.1/faq/install/)
vermeldt ondersteuning van Python 3.15 vanaf Django 6.1.3.
De [allauth-vereisten](https://docs.allauth.org/en/latest/installation/requirements.html)
noemen Python 3.15 en Django 4.2 of hoger. Dit is documentatiecontrole, geen
vervanging voor integratietests.

Bij daadwerkelijke implementatie opnieuw controleren: nieuwste stabiele,
onderling compatibele versies, inclusief overige dependencies, buildtools en
containerbasis. Geen prereleases of zwevende `latest`-tags als vervanging voor
een reproduceerbare build: vastleggen welke versies daadwerkelijk gebruikt
zijn en updates bewust uitvoeren. Als de nieuwste versie niet compatibel is,
de afwijking bespreken in plaats van ongemerkt een oudere versie kiezen.

De SQLite-versie die Python daadwerkelijk gebruikt, hangt af van de meegeleverde
of gekoppelde bibliotheek in het containerimage. Een nieuwe `sqlite3`-CLI of
Pythonversie alleen bewijst niet dat de applicatie de nieuwste SQLite gebruikt;
de runtimeversie moet afzonderlijk worden gecontroleerd. De exacte Ubuntu-
release, CPU-architectuur, containerruntime en productie-webserver zijn nog
niet gekozen of op versies gecontroleerd.

## Aandachtspunten voor het latere plan

- **Duurzame opslag**: SQLite is een database, maar heeft geen aparte server
  nodig. Databasebestanden moeten containervervanging en updates overleven;
  opslag, back-up en herstel horen bij het plan. Geschiktheid bij gelijktijdige
  schrijfacties moet worden beoordeeld; er is geen bewezen gebruikerslimiet
  of aanleiding om nu al een andere database op te leggen.
- **SMTP**: Ziggo vermeldt `smtp.ziggo.nl`, poort `587`, versleuteling en
  verplichte authenticatie met het volledige e-mailadres en e-mailwachtwoord.
  STARTTLS op poort 587 is het voorlopige uitgangspunt, zonder TLS-controle
  uit te schakelen. [Officiële Ziggo-instellingen](https://www.ziggo.nl/klantenservice/e-mail/serverinstellingen)
  zijn gecontroleerd op 2026-11-28.
- **Mailbezorging**: bereikbaarheid vanaf de doelserver, toegestaan
  afzenderadres, eventuele limieten en daadwerkelijke aflevering moeten later
  worden gecontroleerd. Er is nu geen verbinding met een mailbox gemaakt
  en geen mail verstuurd. Een bevestigingsmail bewijst controle over een
  mailbox, niet automatisch de bevoegdheid van een ouder.
- **Setupscript**: gewenst resultaat is een begrijpelijke, herhaalbare
  installatie met configuratie van onder meer publieke URL, opslag en SMTP.
  Geheimen niet tonen of loggen; configuratie buiten versiebeheer en met
  beperkte toegang bewaren. Opnieuw uitvoeren mag bestaande voortgang niet
  wissen. Controles op bereikbaarheid en configuratie moeten fouten duidelijk
  melden; een testmail alleen na expliciete keuze van de beheerder.
- **Productievoorwaarden**: HTTPS, afzenderinstellingen, veilige publieke
  bevestigingslinks en beheer van geheimen moeten worden uitgewerkt. Het
  ontwikkelserverproces is geen productieplan.
- **Geen leeftijdsrestrictie betekent niet geen kinderbescherming**: geen
  leeftijdsgrens bij registratie is verenigbaar met een kindgerichte cursus,
  maar de toepasselijke privacy- en toestemmingsregels blijven gelden.
  Of een kind een eigen e-mailadres gebruikt of via een ouder wordt
  geregistreerd, is nog niet besloten. Zie `research.md`, S18–S19.

## Visuele richting: modern, geitig en vriendelijk

Als richting voor latere ontwerpkeuzes: een herkenbare geitenmascotte,
vriendelijke illustraties, duidelijke typografie, rustige oefenschermen en
korte, luchtige aanmoediging. Bijvoorbeeld: "Geit gedaan!" na een prestatie.
Dit is illustratief, geen vastgestelde tekst of bewezen motivatiemethode.

Humor mag nooit een kind uitlachen om fouten, leesniveau of tempo. Geintjes
mogen uitleg niet onbegrijpelijk maken, het oefenen niet verstoren en geen
druk zetten om door te spelen. Het thema wordt met kinderen getoetst; modern
betekent niet automatisch meer animaties, geluid of beloningen.

Deze richting werkt de nieuwe gebruikerswens uit binnen de bestaande
concept-constitution en vervangt het didactische onderzoek niet.
