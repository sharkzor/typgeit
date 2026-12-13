"""De volledige oefenroute (6 modules) en de Herhaalplek.

Volgorde en omvang zijn redactionele keuzes (hypothese), geen bewezen oefendosis en niet
getoetst met kinderen. Zie specs/003-volledige-cursus-hosting/.

Introductiestappen (de route) en herhaalteksten zijn gescheiden: alleen routestappen tellen
mee voor de voortgang. Herhaalteksten kunnen met hetzelfde Attempt-model worden bewaard.
"""

from dataclasses import dataclass

from . import content_exam, content_repeat, content_route, guidance
from .curriculum import MODULE_TITLE as MODULE1_TITLE
from .curriculum import MOMENTS as MODULE1_MOMENTS
from .curriculum import SPACE, Exercise, Moment, Step
from .exercises import EXERCISES
from .guidance import GATING_STATES, NEEDS_PRACTICE_STATES, STATE_LABELS

CAPITAL_NOTE = (
    "Hoofdletters en leestekens komen later in de route; hier typ je nog gewone kleine letters."
)


@dataclass(frozen=True)
class Module:
    number: int
    title: str
    intro: str
    summary: str
    moments: tuple

    @property
    def steps(self):
        return tuple(step for moment in self.moments for step in moment.steps)


@dataclass(frozen=True)
class Practice(Exercise):
    kind: str = "repeat"  # repeat | final
    module: int = 1
    number: int = 1
    style: str = "sentence"  # drill | words | sentence


@dataclass(frozen=True)
class Exam(Exercise):
    """Eindopdrachttekst: geen routestap en geen herhaaltekst."""

    number: int = 1


def _build_modules():
    modules = [
        Module(
            1,
            MODULE1_TITLE,
            "Je vingers vinden de thuisrij: f j d k s l, daarna e en i en de spatie.",
            "f j d k s l e i en spatie",
            MODULE1_MOMENTS,
        )
    ]
    for number, title, intro, summary, moment_data in content_route.MODULE_DATA:
        moments = []
        for moment_number, (m_title, m_intro, new_keys, steps) in enumerate(moment_data, start=1):
            built = []
            for position, (s_title, goal, expl, text, tip, style) in enumerate(steps, start=1):
                built.append(
                    Step(
                        slug=f"m{number}-{moment_number}-{position}",
                        title=s_title,
                        goal=goal,
                        explanation=expl,
                        text=text,
                        tip=tip,
                        module=number,
                        moment=moment_number,
                        position=position,
                        new_keys=tuple(new_keys) if position == 2 else (),
                        style=style,
                        is_warmup=position == 1,
                    )
                )
            moments.append(Moment(moment_number, m_title, m_intro, tuple(built)))
        modules.append(Module(number, title, intro, summary, tuple(moments)))
    return tuple(modules)


MODULES = _build_modules()
MODULE_BY_NUMBER = {module.number: module for module in MODULES}
STEPS = tuple(step for module in MODULES for step in module.steps)
STEP_BY_SLUG = {step.slug: step for step in STEPS}
ROUTE_SLUGS = tuple(step.slug for step in STEPS)
ROUTE_INDEX = {slug: index for index, slug in enumerate(ROUTE_SLUGS)}
MOMENT_COUNT = sum(len(module.moments) for module in MODULES)

# Toetsen die vóór elke stap bekend zijn (voor warming-up en tests)
_KNOWN_BEFORE = {}
_seen = set()
for _step in STEPS:
    _KNOWN_BEFORE[_step.slug] = frozenset(_seen)
    _seen.update(_step.new_keys)
ALL_ROUTE_KEYS = frozenset(_seen)
del _seen, _step


def _build_practice():
    items = []
    for module_number, repeats in content_repeat.MODULE_REPEATS.items():
        for number, (title, goal, expl, text, tip, style) in enumerate(repeats, start=1):
            items.append(
                Practice(
                    slug=f"herhaal-{module_number}-{number}",
                    title=title,
                    goal=goal,
                    explanation=expl,
                    text=text,
                    tip=tip,
                    kind="repeat",
                    module=module_number,
                    number=number,
                    style=style,
                )
            )
    for number, (title, goal, expl, text, tip) in enumerate(content_repeat.FINAL_TEXTS, start=1):
        items.append(
            Practice(
                slug=f"lang-{number}",
                title=title,
                goal=goal,
                explanation=expl,
                text=text,
                tip=tip,
                kind="final",
                module=6,
                number=number,
                style="sentence",
            )
        )
    return tuple(items)


PRACTICE = _build_practice()
PRACTICE_BY_SLUG = {item.slug: item for item in PRACTICE}
REPEATS_BY_MODULE = {
    module.number: tuple(p for p in PRACTICE if p.kind == "repeat" and p.module == module.number)
    for module in MODULES
}
FINAL_TEXTS = tuple(p for p in PRACTICE if p.kind == "final")
_LEGACY = {exercise.slug: exercise for exercise in EXERCISES}

EXAM = tuple(
    Exam(
        slug=f"eind-{number}",
        title=title,
        goal=goal,
        explanation=expl,
        text=text,
        tip=tip,
        number=number,
    )
    for number, (title, goal, expl, text, tip) in enumerate(content_exam.EXAM_TEXTS, start=1)
)
EXAM_BY_SLUG = {exam.slug: exam for exam in EXAM}


def tempo_goal(step):
    """Verplicht moduletempo van een routestap, of None bij een opdracht met nieuwe toetsen."""
    return None if step.new_keys else guidance.ROUTE_TEMPO_GOALS[step.module]


def known_keys_before(step):
    return set(_KNOWN_BEFORE[step.slug])


def known_keys_through(step):
    return known_keys_before(step) | set(step.new_keys)


def keys_through_module(number):
    keys = set()
    for step in MODULE_BY_NUMBER[number].steps:
        keys.update(step.new_keys)
    for other in MODULES:
        if other.number < number:
            for step in other.steps:
                keys.update(step.new_keys)
    return keys


def lookup(slug):
    """Vind een routestap, een herhaaltekst, een eindopdrachttekst of een losse proefoefening."""
    return (
        STEP_BY_SLUG.get(slug)
        or PRACTICE_BY_SLUG.get(slug)
        or EXAM_BY_SLUG.get(slug)
        or _LEGACY.get(slug)
    )


def step_after(step):
    index = ROUTE_INDEX[step.slug]
    return STEPS[index + 1] if index + 1 < len(STEPS) else None


def moment_of(step):
    return MODULE_BY_NUMBER[step.module].moments[step.moment - 1]


def module_of(step):
    return MODULE_BY_NUMBER[step.module]


def new_keys_of(step):
    """Toetsen met een uitleg in deze opdracht, zonder spatie als losse nieuwe letter."""
    return [key for key in step.new_keys if key != SPACE]


def uses_plain_text_note(step):
    """Zinnen zonder hoofdletter of punt krijgen een korte uitleg, zolang die nog ontbreken."""
    if step.style != "sentence":
        return False
    return not (set(step.text) & (set("?!.,") | set("ABCDEFGHIJKLMNOPQRSTUVWXYZ")))


def route_progress(done_slugs, states=None):
    """Voortgang uit unieke bewaarde routestappen. Herhaalteksten en losse proefoefeningen
    tellen niet mee; bezoek aan de laatste stap evenmin.

    `done_slugs` zijn de geoefende stappen (er is een poging). `states` (slug -> uitkomst van
    guidance.step_state) bepaalt wat er is gehaald en wat nog oefenen is. Een stap met een
    openstaande herkansing telt als geoefend maar laat de route nog niet verder gaan."""
    done = {slug for slug in done_slugs if slug in ROUTE_INDEX}
    states = {slug: info for slug, info in (states or {}).items() if slug in ROUTE_INDEX}
    state_of = {slug: states[slug]["state"] if slug in states else "legacy" for slug in done}
    passed = {slug for slug in done if state_of[slug] not in GATING_STATES}
    next_step = next((step for step in STEPS if step.slug not in passed), None)
    modules = {}
    for module in MODULES:
        slugs = {step.slug for step in module.steps}
        modules[module.number] = {
            "count": len(slugs & done),
            "total": len(slugs),
            "complete": len(slugs & passed) == len(slugs),
            "met": sum(state_of[s] == "met" for s in slugs & done),
            "needs": sum(state_of[s] in NEEDS_PRACTICE_STATES for s in slugs & done),
        }
    needs = [
        {"step": step, "state": state_of[step.slug], "label": STATE_LABELS[state_of[step.slug]]}
        for step in STEPS
        if step.slug in done and state_of[step.slug] in NEEDS_PRACTICE_STATES
    ]
    warmup = None
    review = None
    if done and next_step is not None:
        moment = moment_of(next_step)
        if next_step.position > 1:
            warmup = moment.steps[0]
        elif next_step.moment > 1:
            warmup = MODULE_BY_NUMBER[next_step.module].moments[next_step.moment - 2].steps[0]
        elif next_step.module > 1:
            previous = MODULE_BY_NUMBER[next_step.module - 1]
            warmup = previous.moments[-1].steps[0]
    if next_step is not None and next_step.module > 1:
        options = REPEATS_BY_MODULE[next_step.module - 1]
        review = options[len(done) % len(options)]
    return {
        "done": done,
        "states": state_of,
        "count": len(done),
        "met_count": sum(state == "met" for state in state_of.values()),
        "needs": needs,
        "total": len(STEPS),
        "modules": modules,
        "next": next_step,
        "next_state": state_of.get(next_step.slug) if next_step else None,
        "all_done": next_step is None,
        "warmup": warmup,
        "review": review,
    }
