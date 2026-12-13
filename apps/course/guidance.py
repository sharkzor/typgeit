"""Begeleide voortgang: voorlopige oefendoelen per routeopdracht en persoonlijk tempo.

De 90% en de modulesnelheden zijn voorlopige beleidskeuzes van de eigenaar, geen bewezen
beheersings- of leeftijdsnormen. Het doel is los van de sterren (die op afgeronde nauwkeurigheid
blijven staan). Zie specs/004-begeleide-voortgang/ en specs/005-tempo-en-sterren/. De browser
spiegelt deze drempels in static/js/guidance.js.
"""

GOAL_PERCENT = 90
# Attempt.goal_version: 0 = oude poging zonder beoordeling, 1 = beoordeeld op alleen 90%
# nauwkeurigheid (004), 2 = beoordeeld volgens 005 (90% en, zonder nieuwe toetsen, het moduletempo).
GOAL_VERSION_ACCURACY = 1
GOAL_VERSION = 2

# Voorlopig verplicht tempo (gestandaardiseerde woorden per minuut) per module, alleen op
# routeopdrachten zonder nieuwe toetsen.
ROUTE_TEMPO_GOALS = {1: 5, 2: 8, 3: 10, 4: 12, 5: 15, 6: 20}

# Eindopdracht: gelijk aan het tempo van module 6. Eigen keuze, geen officiële norm.
EXAM_TEMPO_GOAL = 20

TEMPO_MIN_ACCURACY = 90
TEMPO_MIN_CHARS = 150
TEMPO_MIN_MS = 20_000

GATING_STATES = frozenset({"retry", "choice"})
PASSED_STATES = frozenset({"met", "advanced", "legacy"})
NEEDS_PRACTICE_STATES = frozenset({"retry", "choice", "advanced"})

STATE_LABELS = {
    "met": "doel gehaald",
    "advanced": "nog oefenen",
    "legacy": "geoefend",
    "choice": "nog oefenen",
    "retry": "nog oefenen",
}


def meets_percent(correct, errors, percent):
    """Ongeronde verhouding in gehele getallen: 179 van 200 (89,5%) haalt 90% niet."""
    total = correct + errors
    return total > 0 and 100 * correct >= percent * total


def goal_met(correct, errors):
    return meets_percent(correct, errors, GOAL_PERCENT)


def tempo_met(correct, active_ms, goal):
    """Ongeronde snelheid: correct / 5 per actieve minuut, dus correct * 12000 / active_ms."""
    return active_ms > 0 and correct * 12_000 >= goal * active_ms


def attempt_goal(correct, errors, active_ms, tempo_goal=None):
    """Beoordeling van één nieuwe poging: beide doelen moeten in dezelfde poging gehaald zijn."""
    accuracy_ok = goal_met(correct, errors)
    speed_ok = None if tempo_goal is None else tempo_met(correct, active_ms, tempo_goal)
    return {
        "accuracy_met": accuracy_ok,
        "speed_met": speed_ok,
        "tempo_goal": tempo_goal,
        "met": accuracy_ok and speed_ok is not False,
    }


def _result(state, lows, rows, advanced, tempo_goal):
    return {
        "state": state,
        "lows": lows,
        "seq": len(rows) + int(advanced),
        "forward": state not in GATING_STATES,
        "tempo_goal": tempo_goal,
    }


def step_state(rows, advanced=False, tempo_goal=None):
    """Afgeleide staat van één routestap uit de pogingen en de keuze.

    `rows` zijn (goal_version, juist, fout[, active_ms]). Zonder `tempo_goal` (opdracht met nieuwe
    toetsen) geldt de begrensde regel van 004: doel gehaald, bewust verder, oude poging, tweede
    lage poging, eerste lage poging. Met `tempo_goal` moeten nauwkeurigheid en tempo in dezelfde
    nieuwe poging gehaald zijn en bestaat er geen keuze om te omzeilen. Eerder verkregen toegang
    (oude poging, oude nauwkeurige poging, bewust verder) blijft behouden, zonder te doen alsof
    het gecombineerde doel gehaald is.
    """
    rows = [(row[0], row[1], row[2], row[3] if len(row) > 3 else None) for row in list(rows)]
    if tempo_goal is None:
        guided = [(c, e) for version, c, e, _ in rows if version >= GOAL_VERSION_ACCURACY]
        lows = sum(not goal_met(c, e) for c, e in guided)
        if any(goal_met(c, e) for c, e in guided):
            state = "met"
        elif advanced:
            state = "advanced"
        elif len(guided) < len(rows):
            state = "legacy"
        elif lows >= 2:
            state = "choice"
        elif lows == 1:
            state = "retry"
        else:
            state = "none"
        return _result(state, lows, rows, advanced, None)
    strict_met = False
    old_pass = False
    lows = 0
    for version, c, e, ms in rows:
        if version >= GOAL_VERSION:
            if ms is not None and attempt_goal(c, e, ms, tempo_goal)["met"]:
                strict_met = True
            else:
                lows += 1
        elif version == GOAL_VERSION_ACCURACY:
            if goal_met(c, e):
                old_pass = True
            else:
                lows += 1
    if strict_met:
        state = "met"
    elif old_pass:
        state = "legacy"
    elif advanced:
        state = "advanced"
    elif any(version < GOAL_VERSION_ACCURACY for version, *_ in rows):
        state = "legacy"
    elif lows:
        state = "retry"
    else:
        state = "none"
    return _result(state, lows, rows, advanced, tempo_goal)


def standard_wpm(length, active_ms):
    """Gestandaardiseerde woorden per minuut (5 tekens = 1 woord), op hele getallen afgerond."""
    return (2 * length * 12_000 + active_ms) // (2 * active_ms)


def tenths_down(numerator, denominator):
    """Gehele tienden naar beneden, zodat 19,9 nooit als 20 wordt getoond."""
    return (numerator * 10) // denominator


def exam_outcome(correct, errors, length, active_ms, paused):
    """Server-beoordeling van één eindopdrachtpoging; een pauze telt nooit voor het diploma."""
    accuracy_ok = goal_met(correct, errors)
    speed_ok = tempo_met(correct, active_ms, EXAM_TEMPO_GOAL)
    return {
        "accuracy_met": accuracy_ok,
        "speed_met": speed_ok,
        "paused": paused,
        "passed": accuracy_ok and speed_ok and not paused and correct == length,
        "accuracy": tenths_down(100 * correct, correct + errors) / 10 if correct + errors else 0.0,
        "wpm": tenths_down(correct * 12_000, active_ms) / 10 if active_ms else 0.0,
    }


def tempo_reason(correct, errors, length, active_ms):
    """None als de poging een tempo-referentie kan zijn, anders waarom niet."""
    if not meets_percent(correct, errors, TEMPO_MIN_ACCURACY):
        return "accuracy"
    if length < TEMPO_MIN_CHARS:
        return "short"
    if active_ms < TEMPO_MIN_MS:
        return "time"
    return None


def tempo_wpm(correct, errors, length, active_ms):
    """Tempo van een geschikte poging, anders None."""
    if tempo_reason(correct, errors, length, active_ms) is not None:
        return None
    return standard_wpm(length, active_ms)


def tempo_outcome(correct, errors, length, active_ms, previous_wpm):
    """Uitkomst van één poging tegenover het referentiepunt van vóór die poging."""
    reason = tempo_reason(correct, errors, length, active_ms)
    if reason is not None:
        return {
            "qualifies": False,
            "reason": reason,
            "wpm": None,
            "previous_wpm": previous_wpm,
            "target_wpm": None,
            "met": None,
        }
    wpm = standard_wpm(length, active_ms)
    target = None if previous_wpm is None else previous_wpm + 1
    return {
        "qualifies": True,
        "reason": None,
        "wpm": wpm,
        "previous_wpm": previous_wpm,
        "target_wpm": target,
        "met": None if target is None else wpm >= target,
    }


def public_rules():
    return {
        "goalPercent": GOAL_PERCENT,
        "tempoMinAccuracy": TEMPO_MIN_ACCURACY,
        "tempoMinChars": TEMPO_MIN_CHARS,
        "tempoMinMs": TEMPO_MIN_MS,
    }
