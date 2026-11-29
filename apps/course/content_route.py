"""Redactionele inhoud van module 2 t/m 6 (module 1 staat in curriculum.py).

Elke opdracht is een tuple (titel, doel, uitleg, tekst, tip, stijl). Stijl: D = vingeroefening
(geen echte woorden), W = losse woorden, S = zin. Alle teksten zijn met de hand geschreven en
gebruiken alleen toetsen die op dat punt al geïntroduceerd zijn. Volgorde en omvang zijn
redactionele keuzes (hypothese), geen bewezen oefendosis. Zie specs/003-volledige-cursus-hosting/.
"""

D, W, S = "drill", "words", "sentence"

WARM = "Nog geen nieuwe toetsen. Begin met wat je al kent."

# (nummer, titel, intro, korte samenvatting, momenten)
# moment = (titel, intro, nieuwe toetsen, opdrachten)
MODULE_DATA = [
    (
        2,
        "Meer letters, meer woorden",
        "Je leert de a en daarna g en h, en typt steeds meer echte Nederlandse woorden.",
        "a, g, h",
        [
            (
                "De a erbij",
                "Opwarmen, daarna de a met je linker pink.",
                "a",
                [
                    (
                        "Opwarmen: bekende woorden",
                        "Woorden met je acht letters opfrissen.",
                        "Nog geen nieuwe toets. Lees de woorden en typ ze rustig.",
                        "kies elk lied de dief kil eis fiks lijf",
                        "Begin op de bultjes van f en j.",
                        W,
                    ),
                    (
                        "Nieuw: de a",
                        "Met je linker pink de a typen.",
                        "De a is voor je linker pink. Die rust op de a, links naast de s. "
                        "Je andere vingers blijven op hun eigen toets. "
                        "Dit is nog een vingeroefening, geen woorden.",
                        "aaa sss aa ss as sa as sa asd das asd das",
                        "Je pink is klein maar sterk. Laat hem rustig wennen.",
                        D,
                    ),
                    (
                        "De a in echte woorden",
                        "Korte woorden met a typen.",
                        "Nu zijn het echte woorden met de a erin.",
                        "al als ja dak kas jas les lees sla lak ijs",
                        "Lees het woord eerst en typ dan.",
                        W,
                    ),
                    (
                        "Een zin met a",
                        "Een korte zin met a typen.",
                        "Een zin zonder hoofdletter en punt. Die leer je later.",
                        "ik deel de kaas",
                        "Lees de zin eerst helemaal.",
                        S,
                    ),
                ],
            ),
            (
                "Woorden met a",
                "Geen nieuwe toetsen. De a komt terug in nieuwe woorden en zinnen.",
                "",
                [
                    (
                        "Opwarmen met de a",
                        "De a met oude toetsen opfrissen.",
                        WARM,
                        "aal aas elf eik dal dia ski ijs",
                        "Pink op de a, wijsvingers op de bultjes.",
                        W,
                    ),
                    (
                        "Dubbele a",
                        "Woorden met aa typen.",
                        "Sommige woorden hebben twee a's achter elkaar. Typ ze rustig.",
                        "kaas kaal slaaf aal aas elfje",
                        "Tik de a twee keer, elke keer met je pink.",
                        W,
                    ),
                    (
                        "Meer woorden met a",
                        "Langere woorden met a typen.",
                        "Woorden met a, f, l en s door elkaar.",
                        "alle alles salade kalf kalfje deksel jakkes fakkel",
                        "Een foutje is niet erg.",
                        W,
                    ),
                    (
                        "Nog een zin",
                        "Een zin met a typen.",
                        "Weer een korte zin, zonder hoofdletter en punt.",
                        "elk jasje is dik",
                        "Lees de zin eerst helemaal.",
                        S,
                    ),
                ],
            ),
            (
                "g en h: even opzij reiken",
                "Opwarmen, daarna g en h met je wijsvingers.",
                "gh",
                [
                    (
                        "Opwarmen: woorden met a",
                        "De bekende letters opfrissen.",
                        WARM,
                        "dak kas jas ijs les lak sla lies",
                        "Begin op de bultjes.",
                        W,
                    ),
                    (
                        "Nieuw: g en h",
                        "Met je wijsvingers g en h typen.",
                        "g is voor je linker wijsvinger, rechts naast de f. "
                        "h is voor je rechter wijsvinger, links naast de j. "
                        "Strek je wijsvinger opzij en kom daarna terug naar f of j. "
                        "Dit zijn vingeroefeningen, geen woorden.",
                        "gg hh gg hh gfg hjh fgf jhj gh hg gh hg",
                        "Na elke toets terug naar de bultjes.",
                        D,
                    ),
                    (
                        "g en h in woorden",
                        "Echte woorden met g of h typen.",
                        "Nu zijn het echte woorden met g of h erin.",
                        "geel heel hees hal haas gaf gas glas gel gek hek",
                        "Je wijsvinger reikt en keert terug.",
                        W,
                    ),
                    (
                        "Een zin met g en h",
                        "Een zin met g en h typen.",
                        "Een zin zonder hoofdletter en punt.",
                        "alles is heel glad",
                        "Lees de zin eerst helemaal.",
                        S,
                    ),
                ],
            ),
            (
                "Alles van module 2 samen",
                "Geen nieuwe toetsen. a, g en h komen samen met de oude letters terug.",
                "",
                [
                    (
                        "Opwarmen: g en h",
                        "g en h terugvinden.",
                        WARM + " Dit zijn vingeroefeningen, geen woorden.",
                        "gh hg fgh jhg dgh khg gah haf ghd",
                        "Terug naar f en j na elke reik.",
                        D,
                    ),
                    (
                        "Woorden met g en h",
                        "Woorden met g en h typen.",
                        "Woorden met g, h en de a.",
                        "hagel kegel dagje gaaf slaagde hele geheel hekje",
                        "Lees het woord eerst, typ dan.",
                        W,
                    ),
                    (
                        "Alle bekende letters mengen",
                        "Woorden met alle nieuwe en oude letters.",
                        "Zo veel verschillende letters tegelijk: neem de tijd.",
                        "gaaf glad hagel hees kegel jakkes alles heel",
                        "Een foutje hoort erbij.",
                        W,
                    ),
                    (
                        "Een zin om af te sluiten",
                        "Een zin met veel letters typen.",
                        "Een zin zonder hoofdletter en punt.",
                        "hij gaf alle kaas",
                        "Je mag stoppen wanneer je wilt.",
                        S,
                    ),
                ],
            ),
        ],
    ),
    (
        3,
        "Op pad naar boven",
        "Je reikt naar de bovenrij met r, u, t en y, en vindt steeds terug naar de thuisrij.",
        "r, u, t, y",
        [
            (
                "r en u: omhoog en terug",
                "Opwarmen, daarna r en u met je wijsvingers.",
                "ru",
                [
                    (
                        "Opwarmen: thuisrij en oude letters",
                        "Bekende woorden opfrissen.",
                        WARM,
                        "ijs kaas glas hagel elk dak hij gaf",
                        "Begin op de bultjes.",
                        W,
                    ),
                    (
                        "Nieuw: r en u",
                        "Met je wijsvingers r en u bereiken.",
                        "De r is voor je linker wijsvinger, boven de f. "
                        "De u is voor je rechter wijsvinger, boven de j. "
                        "Reik omhoog en kom terug naar de thuisrij. "
                        "Dit zijn vingeroefeningen, geen woorden.",
                        "rr uu rr uu frf juj rf uj fru jur",
                        "Reik omhoog en kom weer terug.",
                        D,
                    ),
                    (
                        "r en u in woorden",
                        "Echte woorden met r of u typen.",
                        "Nu zijn het echte woorden met r of u erin.",
                        "rij reis ruil huis huid uur duur lui ui uil",
                        "Spreek het woord zacht in je hoofd uit.",
                        W,
                    ),
                    (
                        "Een zin met r en u",
                        "Een korte zin met r of u typen.",
                        "Een zin zonder hoofdletter en punt.",
                        "de uil is raar",
                        "Lees de zin eerst helemaal.",
                        S,
                    ),
                ],
            ),
            (
                "Woorden met r en u",
                "Geen nieuwe toetsen. r en u komen terug in nieuwe woorden.",
                "",
                [
                    (
                        "Opwarmen: r en u",
                        "r en u terugvinden.",
                        WARM + " Dit zijn vingeroefeningen, geen woorden.",
                        "ru ur rur uru fru jur dru kur",
                        "Wijsvingers terug naar de bultjes.",
                        D,
                    ),
                    (
                        "Woorden met ru en ui",
                        "Woorden met r en u typen.",
                        "Woorden waar r en u samen in zitten.",
                        "kaars kruid gruis ruig druk jurk sluier laurier",
                        "Lees het woord eerst, typ dan.",
                        W,
                    ),
                    (
                        "Meer woorden met r",
                        "Woorden met r en a typen.",
                        "Veel woorden hebben een r. Dat is een goede toets om te kennen.",
                        "gaar haar jaar raar daar elkaar lekker dikker iedere",
                        "Een foutje is niet erg.",
                        W,
                    ),
                    (
                        "Nog een zin",
                        "Een zin met r en u typen.",
                        "Weer een korte zin, zonder hoofdletter en punt.",
                        "hij huilde luid",
                        "Neem de tijd.",
                        S,
                    ),
                ],
            ),
            (
                "t en y: schuin omhoog",
                "Opwarmen, daarna t en y met je wijsvingers.",
                "ty",
                [
                    (
                        "Opwarmen: woorden met r en u",
                        "De bekende letters opfrissen.",
                        WARM,
                        "kruid jurk haar jaar daar gaar lekker kaars",
                        "Begin op de bultjes.",
                        W,
                    ),
                    (
                        "Nieuw: t en y",
                        "Met je wijsvingers t en y bereiken.",
                        "De t is voor je linker wijsvinger, rechts naast de r. "
                        "De y is voor je rechter wijsvinger, links naast de u. "
                        "Reik schuin omhoog vanaf f of j en kom terug. "
                        "Dit zijn vingeroefeningen, geen woorden.",
                        "tt yy tt yy ftf jyj gtg hyh tg yh tf yj",
                        "Eerst reiken, dan terugkeren.",
                        D,
                    ),
                    (
                        "De t in woorden",
                        "Echte woorden met t typen.",
                        "De t komt in heel veel woorden voor, ook in geit.",
                        "tak tas tal taart tijd stil stuk stal stad staart geit tijger",
                        "Ook hier: lees eerst, typ dan.",
                        W,
                    ),
                    (
                        "De y in een paar woorden",
                        "Woorden met y typen.",
                        "De y komt maar in weinig Nederlandse woorden voor. "
                        "Hier zijn twee: een yeti en een jury.",
                        "yeti jury yeti jury",
                        "Rustig. De y ligt hoog en ver weg.",
                        W,
                    ),
                ],
            ),
            (
                "Woorden met t en y",
                "Geen nieuwe toetsen. t en y komen terug in woorden.",
                "",
                [
                    (
                        "Opwarmen: de t",
                        "Woorden met t opfrissen.",
                        WARM,
                        "tak tas stil stuk geit tijd uit ruit",
                        "Wijsvinger terug naar f na elke t.",
                        W,
                    ),
                    (
                        "Langere woorden met t",
                        "Woorden met t en veel andere letters typen.",
                        "Langere woorden vragen meer aandacht.",
                        "tafel tegel tekst stekel kasteel geluid geluk gelukt",
                        "Lees het woord eerst, typ dan.",
                        W,
                    ),
                    (
                        "Nog meer woorden met t",
                        "Een mix van woorden met t en r.",
                        "Een mix van de letters die je nu kent.",
                        "stekker slager hert ster sterk reeks deur stuur dutje riet",
                        "Een foutje is niet erg.",
                        W,
                    ),
                    (
                        "Een zin met t",
                        "Een zin met t typen.",
                        "Een zin zonder hoofdletter en punt.",
                        "de geit eet taart",
                        "Lees de zin eerst helemaal.",
                        S,
                    ),
                ],
            ),
            (
                "Zinnen met de nieuwe letters",
                "Geen nieuwe toetsen. Korte zinnen met r, u, t en y.",
                "",
                [
                    (
                        "Opwarmen: woorden",
                        "Woorden met alle letters tot nu toe.",
                        WARM,
                        "stil stuk tijd geit staart huis uil raar",
                        "Begin op de bultjes.",
                        W,
                    ),
                    (
                        "Een zin over een tijger",
                        "Een zin typen.",
                        "Een zin zonder hoofdletter en punt.",
                        "de tijger heeft kaas",
                        "Lees de zin eerst helemaal.",
                        S,
                    ),
                    (
                        "Een zin over een yeti",
                        "Een zin met y typen.",
                        "Hier komt de y in een zin voor.",
                        "de yeti heeft gras",
                        "Rustig aan, de y ligt ver weg.",
                        S,
                    ),
                    (
                        "Een zin over de jury",
                        "Nog een zin typen.",
                        "Weer een korte zin, zonder hoofdletter en punt.",
                        "de jury is stil",
                        "Je mag stoppen wanneer je wilt.",
                        S,
                    ),
                ],
            ),
        ],
    ),
    (
        4,
        "De bovenrij verder verkennen",
        "Je ringvingers en pinken reiken omhoog naar o, p, w en q.",
        "o, p, w, q",
        [
            (
                "o en p: ring en pink omhoog",
                "Opwarmen, daarna o en p.",
                "op",
                [
                    (
                        "Opwarmen: woorden met t",
                        "De bekende letters opfrissen.",
                        WARM,
                        "tafel tegel stekel geluid kasteel dutje stuur hert",
                        "Begin op de bultjes.",
                        W,
                    ),
                    (
                        "Nieuw: o en p",
                        "Met ring- en pink o en p bereiken.",
                        "De o is voor je rechter ringvinger, boven de l. "
                        "De p is voor je rechter pink, een rij hoger, rechts naast de o. "
                        "Je pink rust normaal op de toets rechts naast de l. "
                        "Dit zijn vingeroefeningen, geen woorden.",
                        "oo pp oo pp lol pop pool pap olo",
                        "Ringvinger en pink hebben tijd nodig. Dat is normaal.",
                        D,
                    ),
                    (
                        "o en p in woorden",
                        "Echte woorden met o of p typen.",
                        "Nu zijn het echte woorden met o of p erin.",
                        "oog ook oor oud of op hoor hoog hooi kool doos poes pet pad",
                        "Lees het woord eerst, typ dan.",
                        W,
                    ),
                    (
                        "Een zin met o en p",
                        "Een korte zin met o of p typen.",
                        "Een zin zonder hoofdletter en punt.",
                        "de poes eet soep",
                        "Lees de zin eerst helemaal.",
                        S,
                    ),
                ],
            ),
            (
                "Woorden met o en p",
                "Geen nieuwe toetsen. o en p komen terug in nieuwe woorden.",
                "",
                [
                    (
                        "Opwarmen: o en p",
                        "Woorden met o en p opfrissen.",
                        WARM,
                        "oog oor oud hoor poes pet pad pot",
                        "Na elke o of p terug naar de thuisrij.",
                        W,
                    ),
                    (
                        "Woorden met p",
                        "Woorden met p typen.",
                        "Sommige woorden hebben een of twee p's.",
                        "paard poot pols plas plek pijp pret papier appel puppy",
                        "Je pink is sterk genoeg. Probeer het rustig.",
                        W,
                    ),
                    (
                        "Woorden met o",
                        "Woorden met o typen.",
                        "Woorden met o in alle soorten.",
                        "kopje potje opa stoep stoel soep sloot rood roos droog",
                        "Een foutje is niet erg.",
                        W,
                    ),
                    (
                        "Een zin met opa",
                        "Een zin met o en p typen.",
                        "Een zin zonder hoofdletter en punt.",
                        "opa is op de stoep",
                        "Lees de zin eerst helemaal.",
                        S,
                    ),
                ],
            ),
            (
                "w en q: nog meer bovenrij",
                "Opwarmen, daarna w en q.",
                "wq",
                [
                    (
                        "Opwarmen: woorden met o en p",
                        "De bekende letters opfrissen.",
                        WARM,
                        "poes paard pot plek opa stoep soep hoog",
                        "Begin op de bultjes.",
                        W,
                    ),
                    (
                        "Nieuw: w en q",
                        "Met je linker ringvinger w en met je linker pink q typen.",
                        "De w is voor je linker ringvinger, boven de s. "
                        "De q is voor je linker pink, boven de a. "
                        "Daarna ga je terug naar de thuisrij. "
                        "Dit zijn vingeroefeningen, geen woorden.",
                        "ww qq ww qq sws aqa ws aq swq aqw",
                        "Reik omhoog en kom terug naar de s en de a.",
                        D,
                    ),
                    (
                        "De w in woorden",
                        "Echte woorden met w typen.",
                        "Nu zijn het echte woorden met w erin.",
                        "wij wie wat waar was wiel wolk woord wortel weide weer water wit wolf",
                        "Lees het woord eerst, typ dan.",
                        W,
                    ),
                    (
                        "De q in een paar woorden",
                        "Woorden met q typen.",
                        "De q komt in het Nederlands bijna altijd samen met de u. "
                        "Deze drie woorden zijn echt, maar je gebruikt ze niet vaak: "
                        "quad (een voertuig), quasi (zogenaamd) en quota (een toegestane hoeveelheid).",
                        "quad quasi quota",
                        "Eerst de q met je pink, dan de u met je wijsvinger.",
                        W,
                    ),
                ],
            ),
            (
                "Woorden met w en q",
                "Geen nieuwe toetsen. w en q komen terug in woorden en zinnen.",
                "",
                [
                    (
                        "Opwarmen: w",
                        "Woorden met w opfrissen.",
                        WARM,
                        "wij wie wat waar was wolk wit wolf",
                        "Linker ringvinger terug naar de s.",
                        W,
                    ),
                    (
                        "Woorden met w en meer",
                        "Woorden met w en andere letters typen.",
                        "Woorden met w, k en t door elkaar.",
                        "kwijt kwaad twee twijfel wekker weg wol wuif",
                        "Lees het woord eerst, typ dan.",
                        W,
                    ),
                    (
                        "Een zin met een wolk",
                        "Een zin met w typen.",
                        "Een zin zonder hoofdletter en punt.",
                        "de wolk is wit",
                        "Lees de zin eerst helemaal.",
                        S,
                    ),
                    (
                        "Een zin met een pauw",
                        "Een zin met w en p typen.",
                        "Weer een korte zin, zonder hoofdletter en punt.",
                        "waar is de pauw",
                        "Neem de tijd.",
                        S,
                    ),
                ],
            ),
            (
                "Zinnen met de bovenrij",
                "Geen nieuwe toetsen. Korte zinnen met letters van de bovenrij.",
                "",
                [
                    (
                        "Opwarmen: woorden van de bovenrij",
                        "Woorden met bovenrijletters opfrissen.",
                        WARM,
                        "wekker wolk poes paard tijger uil water pauw",
                        "Begin op de bultjes.",
                        W,
                    ),
                    (
                        "Een zin over een wekker",
                        "Een zin typen.",
                        "Een zin zonder hoofdletter en punt.",
                        "de wekker is kwijt",
                        "Lees de zin eerst helemaal.",
                        S,
                    ),
                    (
                        "Een zin over een poes",
                        "Een langere zin typen.",
                        "Een iets langere zin. Neem de tijd.",
                        "de poes ligt op de stoep",
                        "Rustig aan. Je hebt alle tijd.",
                        S,
                    ),
                    (
                        "Een zin over een geit",
                        "Nog een zin typen.",
                        "Weer een zin, zonder hoofdletter en punt.",
                        "de geit eet appels",
                        "Je mag stoppen wanneer je wilt.",
                        S,
                    ),
                ],
            ),
        ],
    ),
    (
        5,
        "Een stapje omlaag",
        "Je vingers gaan ook naar de onderste rij: v, m, b, n, c, x en z.",
        "v, m, b, n, c, x, z",
        [
            (
                "v en m: onder de thuisrij",
                "Opwarmen, daarna v en m met je wijsvingers.",
                "vm",
                [
                    (
                        "Opwarmen: woorden van de bovenrij",
                        "De bekende letters opfrissen.",
                        WARM,
                        "wie wat waar water wolk wit poes paard",
                        "Begin op de bultjes.",
                        W,
                    ),
                    (
                        "Nieuw: v en m",
                        "Met je wijsvingers v en m bereiken.",
                        "De v is voor je linker wijsvinger, onder de f. "
                        "De m is voor je rechter wijsvinger, onder de j. "
                        "Strek je vinger naar beneden en kom terug naar de thuisrij. "
                        "Dit zijn vingeroefeningen, geen woorden.",
                        "vv mm vv mm fvf jmj vf mj fvf jmj vm mv",
                        "Naar beneden en weer terug.",
                        D,
                    ),
                    (
                        "De v in woorden",
                        "Echte woorden met v typen.",
                        "Nu zijn het echte woorden met v erin.",
                        "vis vier vijf vol voor veel vet vuur vlag vork vers viool",
                        "Lees het woord eerst, typ dan.",
                        W,
                    ),
                    (
                        "De m in woorden",
                        "Echte woorden met m typen.",
                        "Nu zijn het echte woorden met m erin.",
                        "mis mes met mal mooi melk meel moe mier muis mus maak lam ham",
                        "Een foutje is niet erg.",
                        W,
                    ),
                ],
            ),
            (
                "Woorden en zinnen met v en m",
                "Geen nieuwe toetsen. v en m komen terug in woorden en zinnen.",
                "",
                [
                    (
                        "Opwarmen: v en m",
                        "Woorden met v en m opfrissen.",
                        WARM,
                        "vis vier veel vuur mes melk mooi muis",
                        "Wijsvingers terug naar de bultjes.",
                        W,
                    ),
                    (
                        "Langere woorden met v en m",
                        "Woorden met v en m typen.",
                        "Langere woorden vragen meer aandacht.",
                        "verhaal vraag vogel mama tomaat appelmoes moeder",
                        "Lees het woord eerst, typ dan.",
                        W,
                    ),
                    (
                        "Een zin over een muis",
                        "Een zin met m typen.",
                        "Een zin zonder hoofdletter en punt.",
                        "de muis eet kaas",
                        "Lees de zin eerst helemaal.",
                        S,
                    ),
                    (
                        "Een zin over appelmoes",
                        "Een zin met m typen.",
                        "Weer een korte zin, zonder hoofdletter en punt.",
                        "mama maakt appelmoes",
                        "Neem de tijd.",
                        S,
                    ),
                ],
            ),
            (
                "b en n: nog een stap",
                "Opwarmen, daarna b en n met je wijsvingers.",
                "bn",
                [
                    (
                        "Opwarmen: v en m in woorden",
                        "De bekende letters opfrissen.",
                        WARM,
                        "vis vier vuur veel mes melk mooi muis",
                        "Begin op de bultjes.",
                        W,
                    ),
                    (
                        "Nieuw: b en n",
                        "Met je wijsvingers b en n bereiken.",
                        "De b is voor je linker wijsvinger, onder de g, rechts naast de v. "
                        "De n is voor je rechter wijsvinger, onder de h, links naast de m. "
                        "Strek je vinger schuin naar beneden en kom terug. "
                        "Dit zijn vingeroefeningen, geen woorden.",
                        "bb nn bb nn fbf jnj bf nj gbg hnh bn nb",
                        "Naar beneden en weer terug.",
                        D,
                    ),
                    (
                        "De b in woorden",
                        "Echte woorden met b typen.",
                        "Nu zijn het echte woorden met b erin.",
                        "bok boer bal bad bed berg bij brood boot bord boek brief bloem",
                        "Lees het woord eerst, typ dan.",
                        W,
                    ),
                    (
                        "De n in woorden",
                        "Echte woorden met n typen.",
                        "Nu zijn het echte woorden met n erin.",
                        "nu nee net nest noot neus naar nul nieuw negen banaan ananas",
                        "Een foutje is niet erg.",
                        W,
                    ),
                ],
            ),
            (
                "Woorden en zinnen met b en n",
                "Geen nieuwe toetsen. b en n komen terug in woorden en zinnen.",
                "",
                [
                    (
                        "Opwarmen: b en n",
                        "Woorden met b en n opfrissen.",
                        WARM,
                        "bok boer bed berg nest noot neus nul",
                        "Wijsvingers terug naar de bultjes.",
                        W,
                    ),
                    (
                        "Langere woorden met b en n",
                        "Woorden met b en n typen.",
                        "Langere woorden vragen meer aandacht.",
                        "ontbijt boterham buiten binnen koken tuin banaan ananas",
                        "Lees het woord eerst, typ dan.",
                        W,
                    ),
                    (
                        "Een zin over een bok",
                        "Een zin met b en n typen.",
                        "Een zin zonder hoofdletter en punt.",
                        "de bok eet een boterham",
                        "Lees de zin eerst helemaal.",
                        S,
                    ),
                    (
                        "Een zin over de tuin",
                        "Een zin met n typen.",
                        "Weer een korte zin, zonder hoofdletter en punt.",
                        "ik ben in de tuin",
                        "Neem de tijd.",
                        S,
                    ),
                ],
            ),
            (
                "De c erbij",
                "Opwarmen, daarna de c met je linker middelvinger.",
                "c",
                [
                    (
                        "Opwarmen: woorden met b en n",
                        "De bekende letters opfrissen.",
                        WARM,
                        "buiten binnen tuin noot neus bij brood boek",
                        "Begin op de bultjes.",
                        W,
                    ),
                    (
                        "Nieuw: de c",
                        "Met je linker middelvinger de c typen.",
                        "De c is voor je linker middelvinger, onder de d. "
                        "Strek je vinger naar beneden en kom terug naar de d. "
                        "Dit is nog een vingeroefening, geen woorden.",
                        "cc dd cc dd dcd cdc dc cd",
                        "Naar beneden en weer terug naar de d.",
                        D,
                    ),
                    (
                        "ch en cht in woorden",
                        "Woorden met c en h typen.",
                        "De c staat vaak vlak voor een h. Je typt eerst de c en daarna de h, kort achter elkaar.",
                        "acht lucht licht dicht echt slecht vacht nacht",
                        "Eerst c met je middelvinger, dan h met je wijsvinger.",
                        W,
                    ),
                    (
                        "Meer woorden met c",
                        "Woorden met c typen.",
                        "Woorden met c in verschillende plekken.",
                        "cirkel citroen chocola circus computer cactus chips school",
                        "Een foutje is niet erg.",
                        W,
                    ),
                ],
            ),
            (
                "x en z: links op de onderrij",
                "Opwarmen, daarna x en z.",
                "xz",
                [
                    (
                        "Opwarmen: woorden met c",
                        "De bekende letters opfrissen.",
                        WARM,
                        "acht lucht licht echt vacht school chips cirkel",
                        "Begin op de bultjes.",
                        W,
                    ),
                    (
                        "Nieuw: x en z",
                        "Met je linker ringvinger x en met je linker pink z typen.",
                        "De x is voor je linker ringvinger, onder de s. "
                        "De z is voor je linker pink, onder de a. "
                        "Daarna ga je terug naar de thuisrij. "
                        "Dit zijn vingeroefeningen, geen woorden.",
                        "xx zz xx zz sxs aza xz zx sxs aza xzx zxz",
                        "Naar beneden en weer terug naar de s en de a.",
                        D,
                    ),
                    (
                        "De x in echte woorden",
                        "Woorden met x typen.",
                        "De x komt niet vaak voor. Deze woorden bestaan echt.",
                        "taxi mix extra examen xylofoon excuus exact",
                        "Lees het woord eerst, typ dan.",
                        W,
                    ),
                    (
                        "De z in woorden",
                        "Echte woorden met z typen.",
                        "De z komt veel vaker voor dan de x.",
                        "zon zee zes zak zus zoek zout zebra zwem zwaar zijn zeep zeil ziek zuur zoet",
                        "Een foutje is niet erg.",
                        W,
                    ),
                ],
            ),
            (
                "Alle letters samen",
                "Geen nieuwe toetsen. Alle 26 letters komen terug in woorden en zinnen.",
                "",
                [
                    (
                        "Opwarmen: x en z",
                        "Woorden met x en z opfrissen.",
                        WARM,
                        "zon zee zes zak zebra zout taxi mix",
                        "Begin op de bultjes.",
                        W,
                    ),
                    (
                        "Langere woorden met z",
                        "Woorden met z typen.",
                        "Langere woorden vragen meer aandacht.",
                        "zomer zaterdag zondag zeven bezem gezellig zakdoek zwemmen",
                        "Lees het woord eerst, typ dan.",
                        W,
                    ),
                    (
                        "Een zin over de zon",
                        "Een zin met z typen.",
                        "Een zin zonder hoofdletter en punt.",
                        "de zon schijnt",
                        "Lees de zin eerst helemaal.",
                        S,
                    ),
                    (
                        "Een zin over een quiz",
                        "Een zin met q, u, i en z typen.",
                        "Weer een korte zin. Nu kan de q ook in quiz.",
                        "we maken een quiz",
                        "Je mag stoppen wanneer je wilt.",
                        S,
                    ),
                ],
            ),
        ],
    ),
    (
        6,
        "Tekst die je zelf tegenkomt",
        "Hoofdletters, punt en komma, vraagteken en uitroepteken, en cijfers: gewone teksten.",
        "Shift, . , ? ! en cijfers",
        [
            (
                "Hoofdletters met de rechter Shift",
                "Opwarmen, daarna hoofdletters bij letters van je linkerhand.",
                "QWERTASDFGZXCVB",
                [
                    (
                        "Opwarmen: alle letters",
                        "Woorden met kleine letters opfrissen.",
                        "Tot nu toe typte je alleen kleine letters en geen punt. "
                        "Dat was bewust zo beperkt. Vanaf nu komt gewone spelling.",
                        "zon zee zebra taxi boek banaan ananas chips",
                        "Begin op de bultjes.",
                        W,
                    ),
                    (
                        "Nieuw: Shift voor een hoofdletter",
                        "Hoofdletters typen met Shift.",
                        "Voor een hoofdletter houd je Shift ingedrukt. Je gebruikt voor Shift altijd de "
                        "andere hand dan voor de letter. Bij een letter van je linkerhand houd je "
                        "met je rechter pink de rechter Shift ingedrukt. Laat daarna los. "
                        "Dit zijn vingeroefeningen, geen woorden.",
                        "Aa Ss Dd Ff Gg Ee Rr Tt Aa Ss Dd Ff Gg",
                        "Eerst Shift vasthouden, dan de letter, dan loslaten.",
                        D,
                    ),
                    (
                        "Namen met een hoofdletter",
                        "Namen typen met een hoofdletter.",
                        "Namen beginnen met een hoofdletter. Hier alleen met letters van je linkerhand.",
                        "Daan Fleur Gert Bas Eva Sara Dirk Femke Cas",
                        "Shift met de andere hand dan de letter.",
                        W,
                    ),
                    (
                        "Een zin met namen",
                        "Een zin met hoofdletters typen.",
                        "Een zin begint met een hoofdletter. De punt aan het einde komt in een volgend moment.",
                        "Daan en Bas zoeken Fleur",
                        "Lees de zin eerst helemaal.",
                        S,
                    ),
                ],
            ),
            (
                "Hoofdletters met de linker Shift",
                "Opwarmen, daarna hoofdletters bij letters van je rechterhand.",
                "YUIOPHJKLNM",
                [
                    (
                        "Opwarmen: namen",
                        "Namen met hoofdletters opfrissen.",
                        WARM,
                        "Daan Fleur Gert Bas Eva Sara Dirk Femke",
                        "Begin op de bultjes.",
                        W,
                    ),
                    (
                        "Nieuw: de linker Shift",
                        "Hoofdletters typen bij letters van je rechterhand.",
                        "Bij een letter van je rechterhand houd je met je linker pink de linker Shift "
                        "ingedrukt. Je hebt altijd Shift met de andere hand dan de letter. "
                        "Dit zijn vingeroefeningen, geen woorden.",
                        "Jj Kk Ll Hh Nn Mm Uu Ii Oo Pp Yy",
                        "Eerst Shift vasthouden, dan de letter, dan loslaten.",
                        D,
                    ),
                    (
                        "Meer namen",
                        "Namen met hoofdletters typen.",
                        "Nu namen met letters van je rechterhand.",
                        "Jan Kees Lisa Hugo Piet Noor Mila Olaf Ilse Yara",
                        "Gebruik de Shift van de andere hand.",
                        W,
                    ),
                    (
                        "Een zin met meer namen",
                        "Een zin met namen typen.",
                        "Een zin met hoofdletters van beide handen. Een punt komt in het volgende moment.",
                        "Jan en Lisa zoeken de poes",
                        "Lees de zin eerst helemaal.",
                        S,
                    ),
                ],
            ),
            (
                "Punt en komma",
                "Opwarmen, daarna punt en komma met je rechterhand.",
                ".,",
                [
                    (
                        "Opwarmen: zinnen met hoofdletters",
                        "Zinnen met hoofdletters opfrissen.",
                        WARM,
                        "Mila en Bas zoeken Hugo",
                        "Begin op de bultjes.",
                        S,
                    ),
                    (
                        "Nieuw: komma en punt",
                        "Komma en punt typen.",
                        "De komma typ je met je rechter middelvinger. Die ligt op de onderste letterrij, "
                        "rechts naast de m. De punt typ je met je rechter ringvinger, rechts naast de komma. "
                        "Dit zijn vingeroefeningen, geen zinnen.",
                        ",, .. ,, .. k, l. k, l. j, k. j, k.",
                        "Middelvinger voor de komma, ringvinger voor de punt.",
                        D,
                    ),
                    (
                        "Een zin met komma",
                        "Een zin met komma en punt typen.",
                        "Vanaf nu gebruiken we gewone spelling: een hoofdletter vooraan en een punt aan het einde.",
                        "Ja, dat weet ik.",
                        "Lees de zin eerst helemaal.",
                        S,
                    ),
                    (
                        "Een zin met twee delen",
                        "Een langere zin met komma typen.",
                        "Een komma scheidt twee delen van een zin.",
                        "De geit eet gras, en de poes eet soep.",
                        "Rustig aan. Je hebt alle tijd.",
                        S,
                    ),
                ],
            ),
            (
                "Vraagteken en uitroepteken",
                "Opwarmen, daarna vraagteken en uitroepteken met Shift.",
                "?!",
                [
                    (
                        "Opwarmen: zinnen met punt en komma",
                        "Zinnen met punt en komma opfrissen.",
                        WARM,
                        "De poes eet soep, en Bas kijkt.",
                        "Begin op de bultjes.",
                        S,
                    ),
                    (
                        "Nieuw: ? en !",
                        "Vraagteken en uitroepteken typen.",
                        "Het vraagteken en het uitroepteken typ je met Shift. "
                        "Bij het vraagteken houd je met je linker pink Shift ingedrukt en tik je met je "
                        "rechter pink de toets rechts naast de punt (bij een US-, US-international- of "
                        "UK-indeling). Het uitroepteken zit samen met de 1 op één toets; daar houd je met je "
                        "rechter pink Shift ingedrukt en tik je met je linker pink. "
                        "Zie je de tekens op jouw toetsenbord ergens anders? Vraag een volwassene om mee te "
                        "kijken. Dit zijn vingeroefeningen, geen zinnen.",
                        "?! ?! ?? !! ?? !! ?! !? ?! !?",
                        "Shift met de andere pink dan voor het teken.",
                        D,
                    ),
                    (
                        "Een vraag en een antwoord",
                        "Een vraag en een uitroep typen.",
                        "Een vraag eindigt op een vraagteken, een uitroep op een uitroepteken.",
                        "Waar is de bok? Hier!",
                        "Lees de zin eerst helemaal.",
                        S,
                    ),
                    (
                        "Een zoekgeraakte sok",
                        "Een vraag en een uitroep met meer woorden typen.",
                        "Nog een vraag en een uitroep.",
                        "Wie heeft mijn sok? Hij is weg!",
                        "Neem de tijd.",
                        S,
                    ),
                ],
            ),
            (
                "Cijfers 1 tot en met 5",
                "Opwarmen, daarna de cijfers 1 tot en met 5 met je linkerhand.",
                "12345",
                [
                    (
                        "Opwarmen: vraag en uitroep",
                        "Vragen en uitroepen opfrissen.",
                        WARM + " Cijfers komen na de warming-up.",
                        "Waar is Sara? Hier, bij de poes!",
                        "Begin op de bultjes.",
                        S,
                    ),
                    (
                        "Nieuw: de cijfers 1 tot en met 5",
                        "De cijfers 1 tot en met 5 typen.",
                        "De cijfers staan in de rij boven de letters. Je linkerhand typt 1 tot en met 5: "
                        "pink 1, ringvinger 2, middelvinger 3 en wijsvinger 4 en 5. Het zijn de cijfers "
                        "in de bovenste rij, niet het aparte cijferblok. "
                        "Dit zijn vingeroefeningen, geen zinnen.",
                        "11 22 33 44 55 12 34 51 23 45 1 2 3 4 5",
                        "Terug naar de thuisrij na elk cijfer.",
                        D,
                    ),
                    (
                        "Tellen met dieren",
                        "Een zin met cijfers typen.",
                        "Een zin met cijfers 1 tot en met 5.",
                        "1 geit, 2 bokken, 3 kippen, 4 koeien en 5 poezen.",
                        "Lees de zin eerst helemaal.",
                        S,
                    ),
                    (
                        "Appels, eieren en peren",
                        "Nog een zin met cijfers typen.",
                        "Nog een zin met cijfers 1 tot en met 5.",
                        "Ik heb 5 appels, 4 eieren en 3 peren.",
                        "Neem de tijd.",
                        S,
                    ),
                ],
            ),
            (
                "Cijfers 6 tot en met 0",
                "Opwarmen, daarna de cijfers 6 tot en met 0 met je rechterhand.",
                "67890",
                [
                    (
                        "Opwarmen: tellen met 1 tot en met 5",
                        "Zinnen met cijfers 1 tot en met 5 opfrissen.",
                        WARM + " Cijfers 6 tot en met 0 komen daarna.",
                        "Ik heb 3 appels en 5 peren.",
                        "Begin op de bultjes.",
                        S,
                    ),
                    (
                        "Nieuw: de cijfers 6 tot en met 0",
                        "De cijfers 6 tot en met 0 typen.",
                        "Je rechterhand typt 6 tot en met 0: wijsvinger 6 en 7, middelvinger 8, "
                        "ringvinger 9 en pink 0. De 0 staat rechts van de 9. "
                        "Dit zijn vingeroefeningen, geen zinnen.",
                        "66 77 88 99 00 67 89 06 78 90 6 7 8 9 0",
                        "Terug naar de thuisrij na elk cijfer.",
                        D,
                    ),
                    (
                        "Meer dieren tellen",
                        "Een zin met grotere getallen typen.",
                        "Getallen van twee cijfers typ je gewoon na elkaar.",
                        "Er zijn 10 geiten en 20 kippen.",
                        "Lees de zin eerst helemaal.",
                        S,
                    ),
                    (
                        "Een brede tuin",
                        "Een zin met 6 tot en met 0 typen.",
                        "Een zin met cijfers 6 tot en met 0.",
                        "Mijn tuin is 9 meter breed en 7 meter lang.",
                        "Neem de tijd.",
                        S,
                    ),
                ],
            ),
            (
                "Alles samen",
                "Geen nieuwe toetsen. Hoofdletters, leestekens en cijfers in gewone zinnen.",
                "",
                [
                    (
                        "Opwarmen: zinnen met cijfers",
                        "Zinnen met cijfers opfrissen.",
                        WARM,
                        "Ik heb 8 appels, 6 peren en 2 bananen.",
                        "Begin op de bultjes.",
                        S,
                    ),
                    (
                        "Geiten tellen",
                        "Een vraag en een antwoord met cijfers typen.",
                        "Een vraag en een antwoord, met hoofdletters, leestekens en cijfers.",
                        "Hoeveel geiten zie jij? Ik zie er 12!",
                        "Lees de zin eerst helemaal.",
                        S,
                    ),
                    (
                        "Een dag om te zwemmen",
                        "Een zin met een datum typen.",
                        "Een zin met een cijfer, hoofdletters en een punt.",
                        "Zaterdag 7 mei gaan Daan en Bas zwemmen.",
                        "Rustig aan. Je hebt alle tijd.",
                        S,
                    ),
                    (
                        "Een quiz met punten",
                        "Een zin met veel verschillende tekens typen.",
                        "Een afsluitende zin met leestekens en cijfers. Daarna weet je alle toetsen van de route. "
                        "Dat betekent niet dat je al blind kunt typen. Daarvoor is veel herhalen nodig.",
                        "We maken een quiz, en Eva wint met 10 punten!",
                        "Je mag stoppen wanneer je wilt.",
                        S,
                    ),
                ],
            ),
        ],
    ),
]
