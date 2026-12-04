"""Begeleide voortgang: voorlopig oefendoel per routeopdracht en persoonlijk tempo.

De 90% is een voorlopige beleidskeuze van de eigenaar, geen bewezen beheersingsnorm. Het doel is
los van de sterren (die op afgeronde nauwkeurigheid blijven staan). Zie
specs/004-begeleide-voortgang/. De browser spiegelt deze drempels in static/js/guidance.js.
"""

GOAL_PERCENT = 90
GOAL_VERSION = 1  # Attempt.goal_version: 0 = oude poging zonder beoordeling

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


def step_state(rows, advanced=False):
    """Afgeleide staat van één routestap uit de pogingen (goal_version, juist, fout) en de keuze.

    Prioriteit: doel gehaald, bewust verder, oude poging, tweede lage poging, eerste lage poging.
    """
    rows = list(rows)
    guided = [(c, e) for version, c, e in rows if version >= GOAL_VERSION]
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
    return {
        "state": state,
        "lows": lows,
        "seq": len(rows) + int(advanced),
        "forward": state not in GATING_STATES,
    }


def standard_wpm(length, active_ms):
    """Gestandaardiseerde woorden per minuut (5 tekens = 1 woord), op hele getallen afgerond."""
    return (2 * length * 12_000 + active_ms) // (2 * active_ms)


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
