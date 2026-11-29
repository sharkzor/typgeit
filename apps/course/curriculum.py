"""Module 1 'Thuis bij de toetsen' (6 oefenmomenten van elk 4 opdrachten) en vingerverdeling.

De volledige route staat in route.py.

Volgorde en omvang zijn redactionele bouwafbakening (hypothese), geen bewezen
oefendosis. Zie specs/002-startmodule-leerlijn/curriculum.md.
"""

from dataclasses import dataclass

from .exercises import Exercise

MODULE_TITLE = "Thuis bij de toetsen"
SPACE = " "

# toets -> (hand, vinger, plek)
KEY_FINGERS = {
    "f": ("linkerhand", "wijsvinger", "op de thuisrij; voel het bultje"),
    "j": ("rechterhand", "wijsvinger", "op de thuisrij; voel het bultje"),
    "d": ("linkerhand", "middelvinger", "op de thuisrij, links naast de f"),
    "k": ("rechterhand", "middelvinger", "op de thuisrij, rechts naast de j"),
    "s": ("linkerhand", "ringvinger", "op de thuisrij, links naast de d"),
    "l": ("rechterhand", "ringvinger", "op de thuisrij, rechts naast de k"),
    "e": ("linkerhand", "middelvinger", "een rij hoger, boven de d; daarna terug naar d"),
    "i": ("rechterhand", "middelvinger", "een rij hoger, boven de k; daarna terug naar k"),
    "a": ("linkerhand", "pink", "op de thuisrij, links naast de s"),
    "g": (
        "linkerhand",
        "wijsvinger",
        "op de thuisrij, rechts naast de f; reik met je linker wijsvinger",
    ),
    "h": (
        "rechterhand",
        "wijsvinger",
        "op de thuisrij, links naast de j; reik met je rechter wijsvinger",
    ),
    "r": ("linkerhand", "wijsvinger", "een rij hoger, rechts naast de e; boven de f"),
    "t": ("linkerhand", "wijsvinger", "een rij hoger, rechts naast de r; reik naar rechts"),
    "y": ("rechterhand", "wijsvinger", "een rij hoger, links naast de u; reik naar links"),
    "u": ("rechterhand", "wijsvinger", "een rij hoger, boven de j"),
    "o": ("rechterhand", "ringvinger", "een rij hoger, rechts naast de i; boven de l"),
    "p": ("rechterhand", "pink", "een rij hoger, rechts naast de o"),
    "w": ("linkerhand", "ringvinger", "een rij hoger, links naast de e; boven de s"),
    "q": ("linkerhand", "pink", "een rij hoger, links naast de w; boven de a"),
    "v": ("linkerhand", "wijsvinger", "een rij lager, onder de f"),
    "b": ("linkerhand", "wijsvinger", "een rij lager, rechts naast de v"),
    "n": ("rechterhand", "wijsvinger", "een rij lager, links naast de m"),
    "m": ("rechterhand", "wijsvinger", "een rij lager, onder de j; rechts naast de n"),
    "c": ("linkerhand", "middelvinger", "een rij lager, onder de d"),
    "x": ("linkerhand", "ringvinger", "een rij lager, onder de s"),
    "z": ("linkerhand", "pink", "een rij lager, links naast de x"),
    ",": ("rechterhand", "middelvinger", "een rij lager, rechts naast de m; onder de k"),
    ".": ("rechterhand", "ringvinger", "een rij lager, rechts naast de komma; onder de l"),
    "1": ("linkerhand", "pink", "bovenste rij, helemaal links, boven de q"),
    "2": ("linkerhand", "ringvinger", "bovenste rij, boven de w"),
    "3": ("linkerhand", "middelvinger", "bovenste rij, boven de e"),
    "4": ("linkerhand", "wijsvinger", "bovenste rij, boven de r"),
    "5": ("linkerhand", "wijsvinger", "bovenste rij, boven de t"),
    "6": ("rechterhand", "wijsvinger", "bovenste rij, boven de y"),
    "7": ("rechterhand", "wijsvinger", "bovenste rij, boven de u"),
    "8": ("rechterhand", "middelvinger", "bovenste rij, boven de i"),
    "9": ("rechterhand", "ringvinger", "bovenste rij, boven de o"),
    "0": ("rechterhand", "pink", "bovenste rij, boven de p"),
    SPACE: ("een van je duimen", "duim", "de lange spatiebalk onderaan"),
}

SHIFT_HELP = {
    "?": (
        "Vraagteken: houd met je linker pink Shift ingedrukt en tik met je rechter pink de toets "
        "rechts naast de punt. Staat dat teken op jouw toetsenbord ergens anders, vraag dan een "
        "volwassene."
    ),
    "!": (
        "Uitroepteken: houd met je rechter pink Shift ingedrukt en tik met je linker pink de 1. "
        "Staat dat teken op jouw toetsenbord ergens anders, vraag dan een volwassene."
    ),
}


def finger_help(key):
    if key in SHIFT_HELP:
        return SHIFT_HELP[key]
    if key.isalpha() and key.isupper():
        letter = key.lower()
        side = "linker" if KEY_FINGERS[letter][0] == "linkerhand" else "rechter"
        other = "rechter" if side == "linker" else "linker"
        return (
            f"Hoofdletter {key}: houd met je {other} pink Shift ingedrukt (de andere hand dan "
            f"de letter) en tik met je {side} {KEY_FINGERS[letter][1]} de {letter}."
        )
    hand, finger, place = KEY_FINGERS[key]
    name = "spatiebalk" if key == SPACE else key
    if key == SPACE:
        return f"Spatiebalk: {hand}, {place}."
    return f"{name}: {hand}, {finger}, {place}."


@dataclass(frozen=True)
class Step(Exercise):
    module: int = 1
    moment: int = 0
    position: int = 0
    new_keys: tuple = ()
    style: str = "drill"  # drill | words | sentence
    is_warmup: bool = False


@dataclass(frozen=True)
class Moment:
    number: int
    title: str
    intro: str
    steps: tuple


def _s(moment, position, title, goal, explanation, text, tip, new="", style="drill", warmup=False):
    return Step(
        slug=f"start-{moment}-{position}",
        title=title,
        goal=goal,
        explanation=explanation,
        text=text,
        tip=tip,
        moment=moment,
        position=position,
        new_keys=tuple(new),
        style=style,
        is_warmup=warmup,
    )


_MOMENT_DATA = [
    (
        1,
        "Voel je startplek",
        "Je leert de plek waar je vingers rusten: f en j, en de spatiebalk.",
        [
            (
                "Wijsvingers op f en j",
                "Je wijsvingers vinden f en j.",
                "Leg je linker wijsvinger op de f en je rechter wijsvinger op de j. "
                "Voel je de bultjes? "
                "Je typt ook spaties met je duim; die oefen je in opdracht 3 extra.",
                "ff jj ff jj fff jjj fff jjj",
                "Kijk naar het scherm, niet naar je handen.",
                "fj ",
            ),
            (
                "Om en om met twee handen",
                "Afwisselen tussen links en rechts.",
                "Typ f met links en j met rechts, om en om.",
                "fj fj fj jf jf jf fjf jfj fjfj jfjf",
                "Laat je andere vingers rustig liggen.",
                "",
            ),
            (
                "Een duim voor de spatie",
                "De spatiebalk met een duim indrukken.",
                "Na elk groepje letters gebruik je een duim voor de spatie. "
                "Welke duim, mag je zelf kiezen.",
                "f j f j ff jj ff jj f j fj jf f j",
                "Tik de spatie licht met de zijkant van je duim.",
                "",
            ),
            (
                "Alles door elkaar",
                "f, j en spatie met elkaar mengen.",
                "Nu door elkaar. Terug naar de bultjes als je even zoek bent.",
                "fj jf ffj jjf fjj jff f jf j fj ff jj",
                "Rustig en nauwkeurig is goed.",
                "",
            ),
        ],
    ),
    (
        2,
        "Je middelvingers doen mee",
        "Eerst opwarmen met wat je kent, daarna komen d en k erbij.",
        [
            (
                "Opwarmen: f, j en spatie",
                "Bekende toetsen even opfrissen.",
                "Nog geen nieuwe toetsen. Begin met wat je al kunt.",
                "ff jj fj jf f j fj jf fff jjj fjf jfj",
                "Begin op de bultjes.",
                "",
            ),
            (
                "Nieuw: d en k",
                "Met je middelvingers d en k typen.",
                "d is voor je linker middelvinger, k voor je rechter middelvinger. "
                "De d ligt links naast de f, de k rechts naast de j. "
                "Je wijsvingers blijven op f en j; je middelvingers rusten op d en k.",
                "dd kk dd kk ddd kkk dk dk kd kd d k",
                "Beweeg alleen de vinger die nodig is.",
                "dk",
            ),
            (
                "d en k met f en j",
                "Nieuwe en oude toetsen mengen.",
                "Nu wissel je tussen vier vingers.",
                "dj kf dj kf df jk df jk fd kj fd kj dk fj",
                "Even zoeken is normaal.",
                "",
            ),
            (
                "Nog eens handwissels",
                "Links en rechts afwisselen, met een ander patroon.",
                "Dezelfde vier letters, in een andere volgorde.",
                "fk dj fk dj kd jf kd jf fdk jkd dkf kjf",
                "Houd je handen ontspannen.",
                "",
            ),
        ],
    ),
    (
        3,
        "De ringvingers sluiten aan",
        "Opwarmen met vier letters, daarna s en l.",
        [
            (
                "Opwarmen: f, j, d en k",
                "De vier bekende letters opfrissen.",
                "Nog geen nieuwe toetsen. Eerst opwarmen.",
                "fd jk fd jk fj dk fj dk dkf kjd fdk jkf",
                "Begin op de bultjes.",
                "",
            ),
            (
                "Nieuw: s en l",
                "Met je ringvingers s en l typen.",
                "s is voor je linker ringvinger, l voor je rechter ringvinger. "
                "De s ligt links naast de d, de l rechts naast de k. "
                "Je andere vingers blijven op hun eigen toets.",
                "ss ll ss ll sss lll sl sl ls ls s l",
                "Ringvingers zijn soms lastig. Dat is gewoon zo.",
                "sl",
            ),
            (
                "Zes letters afwisselen",
                "Zes toetsen met twee handen mengen.",
                "Links en rechts wisselen met zes letters.",
                "sj lf sk ld sj lf sk ld fl js dk fl",
                "Terug naar de bultjes als je zoek bent.",
                "",
            ),
            (
                "Groepjes met spaties",
                "Spaties tussen groepjes letters.",
                "Gebruik een duim voor de spatie tussen de groepjes.",
                "fds jkl fds jkl sdf lkj sdf lkj sl dk fj sl dk fj",
                "Spatie met een duim, letters met de rest.",
                "",
            ),
        ],
    ),
    (
        4,
        "Nog eens op verkenning",
        "Geen nieuwe toetsen. Je bekijkt wat je kent in nieuwe volgorden.",
        [
            (
                "Ankers: f en j",
                "Terug naar de bultjes van je wijsvingers.",
                "Geen nieuwe toetsen. Begin bij f en j.",
                "fjf jfj fff jjj fj jf fjf jfj ff jj fj jf",
                "Voel de bultjes.",
                "",
            ),
            (
                "De middelvingers opnieuw",
                "d en k terugvinden.",
                "Je middelvingers doen weer mee.",
                "fd jk fdf jkj dfd kjk dk kd dkd kdk fd jk",
                "Terug naar de thuisrij na elke toets.",
                "",
            ),
            (
                "Ringvingers met oude toetsen",
                "s en l met de toetsen die je al kent.",
                "Je ringvingers doen mee.",
                "sf lj sd lk sfs ljl sdk lkd fs jl ds kl",
                "Rustig. Ringvingers hebben tijd nodig.",
                "",
            ),
            (
                "Een andere mix",
                "Alle zes letters in een nieuwe volgorde.",
                "Een nieuwe reeks met alle letters die je kent.",
                "slk dfj lsd kjf sdl jkf fsl jdk sfl kjd sf jl",
                "Je mag stoppen wanneer je wilt.",
                "",
            ),
        ],
    ),
    (
        5,
        "Een klein stapje omhoog",
        "Opwarmen, daarna e en i: een toets hoger, en weer terug.",
        [
            (
                "Opwarmen: zes letters",
                "De bekende zes letters opfrissen.",
                "Nog geen e of i. Eerst opwarmen.",
                "sdf jkl sdf jkl fds lkj dsf kjl sf lj ds kl",
                "Begin op de bultjes.",
                "",
            ),
            (
                "Nieuw: e en i",
                "Met je middelvingers e en i bereiken en terugkeren.",
                "Voor e reikt je linker middelvinger van de d omhoog, "
                "voor i je rechter middelvinger van de k. "
                "Daarna ga je terug naar de thuisrij. Dit zijn nog vingeroefeningen, geen woorden.",
                "ded kik ded kik fef jij sel lil dee kii",
                "Reik omhoog en kom weer terug.",
                "ei",
            ),
            (
                "Echte woordjes",
                "Korte Nederlandse woorden typen.",
                "Nu zijn het echte woorden: lees ze en typ ze rustig.",
                "de ik is die les lees kies kei dik",
                "Lees het woord eerst en typ dan.",
                "",
            ),
            (
                "Een andere woordenmix",
                "Nieuwe woorden met dezelfde toetsen.",
                "Andere woorden met de toetsen die je kent.",
                "ei elk lied dief slede kil lijf fiks eis",
                "Een foutje is niet erg.",
                "",
            ),
        ],
    ),
    (
        6,
        "Woorden worden zinnen",
        "Opwarmen met alle acht letters, dan woorden en korte zinnen.",
        [
            (
                "Opwarmen: acht letters",
                "Alle bekende toetsen even opfrissen.",
                "Nog geen nieuwe toetsen. Dit zijn vingeroefeningen, geen woorden.",
                "fjd ksl eid kij sef lid dek sij fel jik esf lik",
                "Begin op de bultjes.",
                "",
            ),
            (
                "Woorden in een nieuwe volgorde",
                "Bekende woorden in een andere volgorde.",
                "Dezelfde soort woorden, maar nu door elkaar.",
                "slede dief eis lijf kil elk fiks lied dik kei die",
                "Lees steeds het volgende woord.",
                "",
            ),
            (
                "Een eerste zin",
                "Een korte zin typen.",
                "Een zin! Hier typ je alleen kleine letters en geen punt. "
                "Hoofdletters en leestekens leer je later.",
                "ik lees de les",
                "Lees de zin eerst helemaal.",
                "",
            ),
            (
                "Nog een zin",
                "Een andere korte zin typen.",
                "Weer een korte zin, ook zonder hoofdletter of punt. Dat komt later.",
                "die kei is dik",
                "Je bent er bijna. Neem de tijd.",
                "",
            ),
        ],
    ),
]

_STYLES = {
    (5, 3): "words",
    (5, 4): "words",
    (6, 2): "words",
    (6, 3): "sentence",
    (6, 4): "sentence",
}

MOMENTS = tuple(
    Moment(
        number=number,
        title=title,
        intro=intro,
        steps=tuple(
            _s(
                number,
                position,
                title=step[0],
                goal=step[1],
                explanation=step[2],
                text=step[3],
                tip=step[4],
                new=step[5],
                style=_STYLES.get((number, position), "drill"),
                warmup=number > 1 and position == 1,
            )
            for position, step in enumerate(steps, start=1)
        ),
    )
    for number, title, intro, steps in _MOMENT_DATA
)
