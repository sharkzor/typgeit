"""Beperkt oefenaanbod: demonstratie van onderdelen, geen volledige of bewezen leerlijn."""

from dataclasses import dataclass


@dataclass(frozen=True)
class Exercise:
    slug: str
    title: str
    goal: str
    explanation: str
    text: str
    tip: str


EXERCISES = [
    Exercise(
        slug="thuisrij-letters",
        title="Geit op de thuisrij",
        goal="Je vingers leren waar ze beginnen.",
        explanation=(
            "Leg je wijsvingers op de f en de j. Voel je de kleine bultjes? Daar start de geit. "
            "Typ de letters één voor één."
        ),
        text="fff jjj ddd kkk sss lll fj fj dk dk sl sl",
        tip="Kijk naar het scherm, niet naar je handen.",
    ),
    Exercise(
        slug="thuisrij-woorden",
        title="Eerste woordjes",
        goal="Korte woorden typen met de thuisrij.",
        explanation="Dezelfde letters, nu als echte woorden. Neem de tijd: een foutje is niet erg.",
        text="als sla lak dak jas kas val vals sla",
        tip="Gebruik na elke spatie je duim.",
    ),
    Exercise(
        slug="bovenrij",
        title="Een verdieping hoger",
        goal="Letters op de bovenste rij vinden.",
        explanation="Je vingers reiken omhoog en keren daarna terug naar de thuisrij.",
        text="wie toe pit pot uit rit tip put ruit",
        tip="Breng je vinger na elke letter terug naar de thuisrij.",
    ),
    Exercise(
        slug="geitenwoorden",
        title="Woorden van de boerderij",
        goal="Woorden typen die je kent.",
        explanation="Bekende woorden uit het weiland. Lees het woord en typ het rustig na.",
        text="geit bok gras hoorn melk weide berg heg stal",
        tip="Spreek het woord zacht in je hoofd uit.",
    ),
    Exercise(
        slug="korte-zinnen",
        title="Een zin per keer",
        goal="Een hele zin typen, met hoofdletter en punt.",
        explanation=(
            "Houd Shift ingedrukt voor een hoofdletter. Bij een punt aan het einde is de zin af."
        ),
        text="De geit springt over de heg. Het gras is lekker.",
        tip="Hoofdletter: Shift met je pink, letter met de andere hand.",
    ),
    Exercise(
        slug="vragen-en-roepen",
        title="Vragen en roepen",
        goal="Leestekens typen: vraagteken en uitroepteken.",
        explanation="Een vraagteken en een uitroepteken hebben Shift nodig. Rustig aan.",
        text="Waar is de bok? Daar staat hij! Mee, mee!",
        tip="Eerst Shift vasthouden, dan het teken.",
    ),
]

BY_SLUG = {exercise.slug: exercise for exercise in EXERCISES}


def get_exercise(slug):
    return BY_SLUG.get(slug)


def next_exercise(slug):
    for index, exercise in enumerate(EXERCISES):
        if exercise.slug == slug and index + 1 < len(EXERCISES):
            return EXERCISES[index + 1]
    return None
