"""Eindopdracht: ontgrendelen, tekstrotatie en het afgeleide diploma.

Het diploma heeft geen eigen opslag: het is de oudste geslaagde eindopdrachtpoging. Wissen of
verwijderen van pogingen laat het dus vanzelf verdwijnen.
"""

from . import guidance
from .models import Attempt
from .route import EXAM, EXAM_BY_SLUG


def exam_attempts(user):
    """Alle eindopdrachtpogingen, oudste eerst."""
    return Attempt.objects.filter(user=user, exercise_slug__in=EXAM_BY_SLUG).order_by("id")


def outcome_of(attempt):
    return guidance.exam_outcome(
        attempt.correct_keystrokes,
        attempt.error_keystrokes,
        attempt.target_length,
        attempt.active_ms,
        attempt.paused,
    )


def next_exam(user):
    """Deterministische rotatie: altijd een andere tekst dan de laatste poging."""
    last = exam_attempts(user).last()
    if last is None:
        return EXAM[user.pk % len(EXAM)]
    index = EXAM.index(EXAM_BY_SLUG[last.exercise_slug])
    return EXAM[(index + 1) % len(EXAM)]


def diploma(user):
    """{"first", "best"} (elk met poging en uitkomst) of None als er nog geen diploma is."""
    passed = []
    for attempt in exam_attempts(user):
        outcome = outcome_of(attempt)
        if outcome["passed"]:
            passed.append({"attempt": attempt, "outcome": outcome})
    if not passed:
        return None
    best = max(passed, key=lambda p: (p["outcome"]["wpm"], p["outcome"]["accuracy"]))
    return {"first": passed[0], "best": best}
