# Decision: Eerst de leerproef onderbouwen

- **Slug**: typcursus
- **Decided**: 2026-11-28
- **Previous decision**: 2026-11-23 — needs-clarification.
- **Verdict**: needs-clarification
- **Artifacts reviewed**: intake.md | research.md | problem.md | concept.md
- **Additional context**: `technical-context.md` van 2026-11-28;
  concept-constitution 0.1.0; antwoorden van de initiatiefnemer in het gesprek.
- **Scope assessed**: optie B, de beperkte leerproef; geen impliciete uitbreiding
  naar de volledige webapp met registratie en productiehosting.

## Scorecard

| Criterion | Rating | Justification |
|-----------|--------|---------------|
| Problem validity | weak | De eerdere mislukking en bezwaren tegen alternatieven zijn concreet gerapporteerd, maar problemen bij de beoogde kinderen zijn nog niet geobserveerd en een onvervulde behoefte is niet vastgesteld. [problem.md, antwoorden 1–3; research.md, Users & Demand] |
| Evidence strength | weak | De verdieping voegt Cito- en AP-uitleg, studies en volledige-tekstsecties van een feedbackreview toe, maar het totale vertrouwen blijft laag: geen directe kindobservaties en beperkte onderbouwing van een concrete Nederlandse thuisaanpak. [research.md, Afbakening, S17–S23 en Gaps & Open Questions] |
| Value vs. inaction | unknown | Gratis en betaalde alternatieven bestaan; hun geschiktheid voor deze gezinnen, de kosten van niets nieuws bouwen en de meerwaarde van een eigen leerproef zijn nog niet bepaald. [problem.md, Cost of Inaction; concept.md, optie A] |
| Feasibility / appetite | unknown | Containerhosting, SQLite en Pythonvoorkeur verduidelijken de productrandvoorwaarden, maar bewijzen geen haalbaar budget: inzet, deskundigheid en veilige toegang tot deelnemers zijn nog onbekend; `medium (weken)` is onbevestigd. [technical-context.md; concept.md, optie B en aanname 7] |
| Strategic fit | adequate | De beperkte leerproef past bij kindgericht leren en welzijn. Geitenthema en humor kunnen daarbij passen; registratie zonder leeftijdsrestrictie verandert de primaire didactische doelgroep niet. De constitution is nog niet bekrachtigd. [problem.md, Goals; technical-context.md; concept-constitution, principes I–V] |
| Risk posture | weak | De grenzen van AVI, oefenduur, feedback en kinderprivacy zijn duidelijker, maar concrete maatregelen en afspraken ontbreken nog. Registratie en SMTP voegen gegevens- en beheeronderwerpen toe; e-mailbevestiging bewijst geen ouderlijke bevoegdheid. [research.md, S17–S23; concept.md, aannamen 3–6; technical-context.md] |

## Verdict & Rationale

**Needs-clarification.** Optie B — een beperkte leerproef, nog geen volledige
cursus — blijft de meest passende richting om verder te onderzoeken. De
probleemvaliditeit en bewijskracht zijn echter beide `weak`; daarmee is een
`go` naar specificatie niet verantwoord. De onbekende meerwaarde ten opzichte
van bestaande opties en de onbekende haalbaarheid zijn aanvullende onzekerheden,
geen stilzwijgend positieve beoordelingen.

Dit is geen afwijzing van het project. De huidige informatie toont evenmin aan
dat een bestaande cursus de behoefte voldoende vervult of dat een eigen aanpak
zinloos is; een `kill` zou daarom ook te stellig zijn. De volgende investering
hoort gericht te zijn op ontbrekende praktijkgegevens en concrete afspraken,
niet op het telkens herschrijven van dezelfde documenten of het al bouwen
van een volledig curriculum of technisch platform.

De antwoorden over thuisgebruik, Nederlandse taal, laptop of desktop en hulp
van een ouder bij de start gelden als opgegeven context. Oudere open vragen in
intake en onderzoek moeten in dat licht worden gelezen. AVI blijft een voorstel
voor tekstmoeilijkheid, niet voor typevoortgang; ongeveer 15 minuten is een
vermoeden over lesduur, geen onderbouwde norm.

## Wat sinds de vorige beoordeling is veranderd

- **Meer inhoudelijke onderbouwing**: AVI is beschreven vanuit Cito; algemene
  privacybeginselen en toestemmingsregels vanuit de AP. Nieuwe studies
  verduidelijken oefenomvang, invloed van lezen en beperkingen van feedback en
  gamification. De eerste beoordeling sprak uitsluitend over abstracts; dat
  geldt niet meer voor alle geraadpleegde literatuur. [research.md, S17–S23]
- **Scherpere afbakening**: `problem.md` onderscheidt zeven resterende vragen;
  `concept.md` koppelt die aan expliciete aannamen en maakt onderscheid tussen
  voorwaarden vooraf en uitkomsten die de proef juist mag onderzoeken.
- **Nieuwe productinput**: Linux-container op Ubuntu, aanvankelijk SQLite,
  Pythonvoorkeur, moderne humoristische geiten-UI, registratie zonder
  leeftijdsrestrictie, SMTP via Ziggo en een setupscript zijn vastgelegd.
  Het Django/Tailwind/HTMX-advies en de opgezochte versies zijn voorbereidende
  input, geen gevalideerde implementatie of bewijs van leerwaarde.
  [technical-context.md]
- **Niet veranderd**: er zijn geen directe kindobservaties, vastgesteld
  inspanningsbudget of concrete afspraken voor veilige deelname toegevoegd.
  Daardoor zijn de doorslaggevende scores niet verhoogd.
  [research.md, Users & Demand; problem.md, Open Questions; concept.md]

## If needs-clarification

De onderstaande vragen blokkeren een onderbouwde specificatie van optie B.
Ze hoeven geen volwaardig productonderzoek of bewezen eindresultaat op te
leveren, maar wel voldoende bewijs en grenzen voor een verantwoorde leerproef.
Er wordt geen bewijs van werkzaamheid van een nog niet bestaande cursus
verlangd: begrip, zelfstandigheid, belasting en eerste leerontwikkeling mogen
juist tijdens de proef worden onderzocht.

1. **Blocking question — behoefte en alternatief**:
   [NEEDS CLARIFICATION: welke concrete belemmeringen ervaren de beoogde
   kinderen en ouders bij een passend bestaand alternatief, en welke daarvan
   rechtvaardigen een eigen leerproef?]
   Leg gerapporteerde ervaringen en waargenomen gebruik apart vast, met context
   en beperkingen. Vergelijk ook een gratis mogelijkheid; prijs en
   afrondingsdruk zijn niet voor ieder aanbod vastgesteld. Nodig is een
   concrete, privacybewust vastgelegde beschrijving van problemen bij de
   beoogde gebruikers, niet een willekeurig voorgeschreven aantal interviews
   of bewijs dat een nieuwe cursus al beter werkt.
   **Revisit stage**: research, daarna define.
2. **Blocking question — leerinhoud en oefenbelasting**:
   [NEEDS CLARIFICATION: welke onderbouwing is bruikbaar voor oefenopbouw,
   herhaling, foutfeedback en motivatie bij deze doelgroep, en welke keuzes
   blijven expliciete hypothesen voor de proef?]
   Gebruik de verdieping om af te bakenen welk leeronderdeel verantwoord
   onderzocht kan worden en waar inhoudelijk oordeel nog nodig is. AVI,
   15 minuten en beloningen zijn geen automatisch bewezen uitgangspunten.
   Een complete leerlijn of optimale oefendosis hoeft vóór de proef niet
   bewezen te zijn; de gekozen hypothesen moeten wel expliciet en
   verantwoord onderzoekbaar zijn.
   **Revisit stage**: shape; research alleen voor concrete resterende
   bewijsleemten of inhoudelijke beoordeling.
3. **Blocking question — beoordeling van de proef**:
   [NEEDS CLARIFICATION: welke passende begin- en vervolgmetingen en
   besliscriteria maken duidelijk of de proef voldoende begrip,
   zelfstandigheid en leerontwikkeling laat zien zonder onaanvaardbare
   belasting?]
   Neem nauwkeurigheid, waar relevant techniek en snelheid, hulpbehoefte,
   frustratie en eventuele latere retentie mee. Leg vast wat de beperkte proef
   niet kan aantonen; presenteer geen willekeurige prestatienorm als bewezen.
   De meetvoorstellen bestaan al, maar de betekenis van gunstige en ongunstige
   bevindingen is nog niet bepaald. Beginmetingen kunnen bij de start van een
   verantwoord ingerichte proef plaatsvinden; resultaten daarvan zijn geen
   voorafgaande eis om het onderzoeksconcept te mogen specificeren.
   **Revisit stage**: define, met passende inhoudelijke beoordeling.
4. **Blocking question — veilige en toegankelijke deelname**:
   [NEEDS CLARIFICATION: onder welke voorwaarden kunnen kinderen en ouders
   deelnemen, welke gegevens zijn daarvoor werkelijk nodig en welke
   privacy-, toestemmings- en toegankelijkheidsmaatregelen zijn passend?]
   De algemene AP-uitleg is inmiddels beschikbaar. Wat ontbreekt zijn afspraken
   over noodzakelijke gegevens, grondslag, bewaartermijn, informatie,
   toestemming waar nodig en beëindiging van deelname. Registratie is een
   productwens, geen bewezen noodzaak voor de leerproef. Beoordeel tevens
   relevante toetsenborden en ondersteuningsbehoeften. Geen leeftijdsrestrictie
   of een bevestigingsmail vervangt de bescherming van kinderen niet.
   Het kader moet verantwoord zijn vóór een besluit over de proef; vereiste
   toestemmingen en maatregelen moeten vóór daadwerkelijke deelname en
   gegevensverwerking geregeld zijn.
   **Revisit stage**: define en shape; research voor ontbrekende
   contextgebonden privacykennis, niet opnieuw uitsluitend algemene AVG-uitleg.
5. **Blocking question — haalbaar budget**:
   [NEEDS CLARIFICATION: welke begrensde inzet van tijd en geld accepteert de
   initiatiefnemer voor de leerproef, en zijn inhoudelijke deskundigheid en
   mogelijkheden voor veilige kindvalidatie beschikbaar?]
   Het budgetvoorstel `medium (weken)` is nog geen afspraak. Gebruik het antwoord
   om optie B te begrenzen of heroverweeg optie A als de proef niet haalbaar is.
   Hosting- en databasevoorkeuren beantwoorden de vraag naar beschikbare tijd,
   geld, inhoudelijke deskundigheid en toegang tot deelnemers niet.
   **Revisit stage**: shape, met input van de initiatiefnemer.

**Eerstvolgende stap**: `/speckit-assess-research slug=typcursus`, gericht op
**praktijkgegevens over behoefte en bestaande alternatieven** (vraag 1),
niet op nog een algemene literatuurronde. De gebruiker moet concrete
ervaringen kunnen aanleveren of veilige betrokkenheid van kinderen en ouders
mogelijk maken; een assistent kan die observaties niet verzinnen.
Budget en mogelijkheden voor deelname moeten daarnaast door de initiatiefnemer
worden bevestigd en bij shape worden verwerkt (vraag 5).

Werk vervolgens de probleemdefinitie en het concept bij waar nieuwe bevindingen
of afspraken dat vereisen. Voer deze beslisstap pas opnieuw uit wanneer er
relevante nieuwe input is; dezelfde opdrachten herhalen zonder die input
verhoogt de bewijskracht niet. Bestaande artefacten worden niet zonder
bevestiging overschreven.

## Handoff status

Geen handoff naar `/speckit-specify` zolang deze beoordeling niet is herzien.
Een later `go` kan uitsluitend de afgebakende leerproef betreffen en betekent
dan nog geen goedkeuring voor een volledige cursus of publieke vrijgave.
De productwensen en technische uitgangspunten blijven bewaard in
`technical-context.md` voor latere specify- en planstappen. Zij gaan niet
verloren, maar zijn geen toestemming om de huidige leerproef ongemerkt uit te
breiden met een productieplatform. Deze beoordeling schrijft geen
specificatie of technische architectuur.
