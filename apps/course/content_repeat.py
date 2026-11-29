"""Herhaalplek: zelfstandig herhaalbare teksten per module en langere eindteksten.

Alles is met de hand geschreven en gebruikt alleen toetsen uit de modules tot en met de
genoemde module. Deze opdrachten tellen niet mee in de voortgang van de introductieroute.
Er is geen volgorde, tijdslimiet of maximum aantal pogingen.
"""

D, W, S = "drill", "words", "sentence"

# module -> lijst van (titel, doel, uitleg, tekst, tip, stijl)
MODULE_REPEATS = {
    1: [
        (
            "Vingers wakker maken",
            "De acht letters van module 1 mengen.",
            "Een vingeroefening, geen woorden. Begin op de bultjes en neem de tijd.",
            "fj dk sl ei jf kd ls ie fjd ksl sdf lkj eid kij fed lik",
            "Voel de bultjes op f en j.",
            D,
        ),
        (
            "Woordjes uit module 1",
            "Bekende woorden in een nieuwe volgorde.",
            "Dezelfde letters, nu als echte woorden.",
            "dik kies lied elk kil lijf eis fiks de dief lees slede ik die les kei",
            "Lees het woord eerst, typ dan.",
            W,
        ),
        (
            "Zinnetjes uit module 1",
            "Korte woorden achter elkaar.",
            "Een rij woorden zonder hoofdletter en punt, zoals in module 1.",
            "de slede is dik ik lees elk lied die kei is kil",
            "Een foutje is niet erg.",
            S,
        ),
    ],
    2: [
        (
            "Vingers wakker met a, g en h",
            "De letters van module 1 en 2 mengen.",
            "Een vingeroefening, geen woorden. Reik rustig naar g en h.",
            "ag ha gag hah aga fag jah dag sag lag hag gaf ahl",
            "Na elke reik terug naar f en j.",
            D,
        ),
        (
            "Woorden met a, g en h",
            "Bekende woorden uit module 2.",
            "Veel woorden met de letters die je nu kent.",
            "alles heel glad kaal kalf kaas jasje hagel kegel gaaf dagje hees gek hek glas",
            "Lees het woord eerst, typ dan.",
            W,
        ),
        (
            "Zinnetjes uit module 2",
            "Korte zinnen achter elkaar.",
            "Korte zinnen zonder hoofdletter en punt, zoals in module 2.",
            "de kas is kaal elk glas is heel hij deelde alle kaas",
            "Lees de zin eerst helemaal.",
            S,
        ),
    ],
    3: [
        (
            "Vingers wakker met r, u, t en y",
            "De letters van module 1 tot en met 3 mengen.",
            "Een vingeroefening, geen woorden. Reik rustig omhoog.",
            "ru ur tu yt rut tur ytr uru tyt ryt tru ugr hrt",
            "Na elke reik terug naar de thuisrij.",
            D,
        ),
        (
            "Woorden met de bovenrij",
            "Bekende woorden uit module 3.",
            "Woorden met r, u, t en y.",
            "geit uil tijger yeti jury staart stuk stil tafel tegel taart huis reis ruit riet",
            "Lees het woord eerst, typ dan.",
            W,
        ),
        (
            "Zinnetjes uit module 3",
            "Korte zinnen achter elkaar.",
            "Korte zinnen zonder hoofdletter en punt.",
            "de tijger heeft kaas de geit eet taart de uil huilt stil",
            "Neem de tijd.",
            S,
        ),
    ],
    4: [
        (
            "Vingers wakker met o, p, w en q",
            "De letters van module 1 tot en met 4 mengen.",
            "Een vingeroefening, geen woorden. Ringvingers en pinken doen mee.",
            "op po wq qw owo pop wop qow opw pow oqp wpo",
            "Na elke reik terug naar de thuisrij.",
            D,
        ),
        (
            "Woorden uit de bovenrij",
            "Bekende woorden uit module 4.",
            "Woorden met o, p, w en q.",
            "oog oor poes paard pot plek opa stoep soep wolk wit water weide wekker kwijt twee quad",
            "Lees het woord eerst, typ dan.",
            W,
        ),
        (
            "Zinnetjes uit module 4",
            "Korte zinnen achter elkaar.",
            "Korte zinnen zonder hoofdletter en punt.",
            "opa is op de stoep de poes eet soep de wolk is wit waar is de pauw",
            "Lees de zin eerst helemaal.",
            S,
        ),
    ],
    5: [
        (
            "Vingers wakker met de onderrij",
            "Alle 26 letters mengen met de nieuwe onderrijletters.",
            "Een vingeroefening, geen woorden. Naar beneden en weer terug.",
            "vm bn cx zv mb nz xc vb mn zx cv bm nc",
            "Na elke reik terug naar de thuisrij.",
            D,
        ),
        (
            "Woorden uit module 5",
            "Bekende woorden uit module 5.",
            "Woorden met v, m, b, n, c, x en z.",
            "vis vogel mes melk boek bloem noot neus citroen chocola taxi mix zon zebra zout quiz",
            "Lees het woord eerst, typ dan.",
            W,
        ),
        (
            "Zinnetjes uit module 5",
            "Korte zinnen achter elkaar.",
            "Korte zinnen zonder hoofdletter en punt.",
            "de zebra zwemt in de zee de boer maakt appelmoes ik ben in de tuin wij maken een quiz",
            "Neem de tijd.",
            S,
        ),
    ],
    6: [
        (
            "Hoofdletters op een rij",
            "Alle letters met een hoofdletter erbij.",
            "Een vingeroefening, geen woorden. Shift met de andere hand dan de letter.",
            "Aa Bb Cc Dd Ee Ff Gg Hh Ii Jj Kk Ll Mm Nn Oo Pp Qq Rr Ss Tt Uu Vv Ww Xx Yy Zz",
            "Eerst Shift, dan de letter, dan loslaten.",
            D,
        ),
        (
            "Een korte uitleg",
            "Zinnen met leestekens en cijfers typen.",
            "Gewone zinnen met een vraagteken, uitroepteken, komma en cijfers.",
            "Wie is dat? Dat is Daan! Hij heeft 3 kippen, 2 geiten en 1 poes.",
            "Lees de zin eerst helemaal.",
            S,
        ),
        (
            "Een grapjas",
            "Een zin met een vraagteken en een uitroepteken typen.",
            "Gewone zinnen met alles wat je geleerd hebt.",
            "Zes geiten, 8 kippen en 1 zebra? Dat klopt niet, grapjas!",
            "Neem de tijd.",
            S,
        ),
    ],
}

# (titel, doel, uitleg, tekst, tip); alle toetsen van de route mogen voorkomen
FINAL_TEXTS = [
    (
        "Een ochtend op de boerderij",
        "Een langere tekst met alle toetsen typen.",
        "Een korte tekst over een boer en een geit. Typ rustig en neem pauze wanneer je wilt.",
        "Op de boerderij begint de dag vroeg. De haan kraait, de koeien loeien en de geit staat al "
        "bij het hek. Boer Daan gooit 3 scheppen graan voor de kippen en vult het water van de "
        "varkens. Daarna zoekt hij zijn laars, want die is alweer weg! Hij vindt hem in de stal, "
        "vlak naast een tevreden geit. Zij kijkt hem aan alsof er niets aan de hand is.",
        "Je mag altijd pauzeren met Esc of de knop.",
    ),
    (
        "Een schooldag vol sommen",
        "Een langere tekst met alle toetsen typen.",
        "Een korte tekst over een schooldag. Typ rustig en neem pauze wanneer je wilt.",
        "Het is maandag en de klas zit vol slaperige kinderen. Juf Femke schrijft 5 sommen op het "
        "bord. Wie weet het antwoord? Niemand zegt iets, tot Sef zijn vinger opsteekt. Het antwoord "
        "is 12, zegt hij trots. De hele klas klapt, want na 3 sommen mogen ze naar buiten. Daar "
        "wacht de pauze, met een appel, een boterham en veel gelach!",
        "Lees een zin eerst helemaal voor je typt.",
    ),
    (
        "Een picknick met een mier",
        "Een langere tekst met alle toetsen typen.",
        "Een korte tekst over een picknick. Typ rustig en neem pauze wanneer je wilt.",
        "Zaterdag gaan we picknicken in het park. In de mand zitten 6 boterhammen, 4 appels, "
        "2 flessen sap en een grote cake. Wie draagt de mand? Dat doet opa, maar hij laat hem bijna "
        "vallen! Gelukkig vangt Bas de cake nog op. Op het gras ligt een mier met een kruimel die "
        "twee keer zo groot is als hijzelf. Respect voor de mier!",
        "Kijk naar het scherm, niet naar je handen.",
    ),
    (
        "De zoekgeraakte sok",
        "Een langere tekst met alle toetsen typen.",
        "Een korte tekst over een sok die kwijt is. Typ rustig en neem pauze wanneer je wilt.",
        "Mijn sok is weg! Ik zocht onder het bed, achter de kast en zelfs in de koelkast. Mijn zusje "
        "zegt dat de wasmachine hem heeft opgegeten. Volgens mijn broer zit hij bij de buren. Dan "
        "hoor ik gekauw in de tuin. De geit heeft mijn sok in haar mond! Ze kijkt me aan en kauwt "
        "rustig verder. Nu heb ik nog maar 1 sok, en de geit heeft er 1 te veel.",
        "Een foutje is niet erg.",
    ),
    (
        "Een geit in de tuin",
        "Een langere tekst met alle toetsen typen.",
        "Een korte tekst over een geit die niet in haar weide blijft. Typ rustig en neem pauze "
        "wanneer je wilt.",
        "Vanochtend stond er een geit in onze tuin. Ze at de tulpen, de sla en bijna ook de "
        "wasknijpers. Mama riep dat ze weg moest gaan, maar de geit keek even op en at rustig door. "
        "Papa kwam met een emmer wortels om haar te lokken. Dat werkte, na 10 minuten en 7 wortels. "
        "Nu staat ze weer in haar eigen weide, en wij hebben geen sla meer.",
        "Neem de tijd. Er is geen haast.",
    ),
    (
        "Een recept voor appelmoes",
        "Een langere tekst met alle toetsen typen.",
        "Een klein recept om te lezen. Koken doe je samen met een volwassene. Typ rustig en neem "
        "pauze wanneer je wilt.",
        "Recept voor appelmoes. Neem 9 appels, 1 citroen en 2 eetlepels suiker. Schil de appels en "
        "snijd ze in stukjes. Doe alles in een pan met een scheutje water. Kook het ongeveer 20 "
        "minuten op laag vuur en roer af en toe. Prak het daarna fijn en laat het afkoelen. Vraag "
        "een volwassene om te helpen bij het koken. Smakelijk!",
        "Lees het recept eerst, typ dan.",
    ),
]
