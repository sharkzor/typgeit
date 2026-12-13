import json
import logging
import uuid

from allauth.account.utils import has_verified_email
from django.contrib import messages
from django.contrib.auth import logout
from django.contrib.auth.decorators import login_required
from django.db import IntegrityError, connection, transaction
from django.db.models import Count, Max
from django.http import Http404, HttpResponse, JsonResponse
from django.shortcuts import redirect, render
from django.urls import reverse
from django.views.decorators.http import require_GET, require_http_methods, require_POST

from . import exam as exams
from . import guidance
from .curriculum import KEY_FINGERS, SHIFT_HELP, finger_help
from .exercises import EXERCISES, next_exercise
from .guidance import STATE_LABELS
from .keyboard import key_map, keyboard_for
from .models import Attempt, RouteAdvance
from .ratings import STAR_THRESHOLDS, accuracy_percent, stars_for_accuracy
from .route import (
    EXAM,
    FINAL_TEXTS,
    MODULE_BY_NUMBER,
    MODULES,
    MOMENT_COUNT,
    PRACTICE,
    PRACTICE_BY_SLUG,
    REPEATS_BY_MODULE,
    ROUTE_INDEX,
    STEP_BY_SLUG,
    STEPS,
    Exam,
    Practice,
    Step,
    keys_through_module,
    known_keys_through,
    lookup,
    moment_of,
    new_keys_of,
    route_progress,
    step_after,
    tempo_goal,
    uses_plain_text_note,
)

logger = logging.getLogger(__name__)

MAX_BODY_BYTES = 1024
MAX_ACTIVE_MS = 60 * 60 * 1000
MAX_ERRORS = 2000


def _can_save(user):
    return user.is_authenticated and has_verified_email(user)


def _step_states(user, slugs=None):
    """Afgeleide staat per routestap voor een ingelogde gebruiker (zie guidance.step_state)."""
    wanted = ROUTE_INDEX if slugs is None else slugs
    attempts = Attempt.objects.filter(user=user, exercise_slug__in=wanted).values_list(
        "exercise_slug", "goal_version", "correct_keystrokes", "error_keystrokes", "active_ms"
    )
    rows = {}
    for slug, version, correct, errors, active_ms in attempts:
        rows.setdefault(slug, []).append((version, correct, errors, active_ms))
    advanced = set(
        RouteAdvance.objects.filter(user=user, exercise_slug__in=wanted).values_list(
            "exercise_slug", flat=True
        )
    )
    return {
        slug: guidance.step_state(
            rows.get(slug, []), slug in advanced, tempo_goal=tempo_goal(STEP_BY_SLUG[slug])
        )
        for slug in set(rows) | advanced
    }


def _route_state(user):
    """Alleen voor een ingelogde gebruiker; gasten krijgen geen bewaarde voortgang."""
    if not user.is_authenticated:
        return None
    states = _step_states(user)
    return route_progress(set(states), states)


def _blocking_step(user, step):
    """Eerste eerdere routestap met een openstaande herkansing; die blokkeert latere stappen."""
    if not user.is_authenticated:
        return None
    states = _step_states(user, {s.slug for s in STEPS[: ROUTE_INDEX[step.slug]]})
    for earlier in STEPS[: ROUTE_INDEX[step.slug]]:
        info = states.get(earlier.slug)
        if info and info["state"] in guidance.GATING_STATES:
            return earlier
    return None


def _best_stars(user):
    """Hoogste sterrenscore van één echte poging per oefening, in één query.

    Elke unieke combinatie van juist en fout is één echte poging; zo worden de beste
    aantallen nooit onafhankelijk van elkaar gecombineerd. Alleen eigen pogingen, ongeacht
    hoe lang geleden."""
    if not user.is_authenticated:
        return {}
    rows = (
        Attempt.objects.filter(user=user)
        .values_list("exercise_slug", "correct_keystrokes", "error_keystrokes")
        .distinct()
    )
    best = {}
    for slug, correct, errors in rows:
        stars = stars_for_accuracy(accuracy_percent(correct, errors))
        if stars > best.get(slug, 0):
            best[slug] = stars
    return best


def _tempo_snapshot(user, slug):
    """Laatste geschikte poging op dezelfde tekst: {"id", "wpm"} of None."""
    for attempt in Attempt.objects.filter(user=user, exercise_slug=slug).order_by("-id"):
        wpm = attempt.tempo_wpm
        if wpm is not None:
            return {"id": attempt.id, "wpm": wpm}
    return None


def _tempo_reference(user, slug):
    snapshot = _tempo_snapshot(user, slug)
    return snapshot["wpm"] if snapshot else None


def _practice_counts(user):
    if not user.is_authenticated:
        return {}
    rows = (
        Attempt.objects.filter(user=user, exercise_slug__in=PRACTICE_BY_SLUG)
        .values("exercise_slug")
        .annotate(n=Count("id"))
    )
    return {row["exercise_slug"]: row["n"] for row in rows}


@require_GET
def home(request):
    stats = {}
    state = _route_state(request.user)
    if request.user.is_authenticated:
        rows = (
            Attempt.objects.filter(user=request.user)
            .values("exercise_slug")
            .annotate(n=Count("id"), last=Max("created_at"))
        )
        stats = {row["exercise_slug"]: row for row in rows}
    best = _best_stars(request.user)
    items = [
        {"exercise": e, "stats": stats.get(e.slug), "best": best.get(e.slug)} for e in EXERCISES
    ]
    next_step = state["next"] if state and state["count"] else None
    modules = []
    for module in MODULES:
        info = state["modules"][module.number] if state else None
        modules.append(
            {
                "module": module,
                "info": info,
                "open": (next_step.module if next_step else 1) == module.number,
                "moments": [
                    {
                        "moment": moment,
                        "steps": [
                            {
                                "step": step,
                                "done": state is not None and step.slug in state["done"],
                                "status": state["states"].get(step.slug) if state else None,
                                "label": STATE_LABELS.get(state["states"].get(step.slug))
                                if state
                                else None,
                                "is_next": state is not None and state["next"] is step,
                                "best": best.get(step.slug),
                                "tempo_goal": tempo_goal(step),
                            }
                            for step in moment.steps
                        ],
                    }
                    for moment in module.moments
                ],
            }
        )
    return render(
        request,
        "course/home.html",
        {
            "items": items,
            "modules": modules,
            "state": state,
            "start_step": next_step or STEPS[0],
            "has_started": bool(state and state["count"]),
            "can_save": _can_save(request.user),
            "total_steps": len(STEPS),
            "moment_count": MOMENT_COUNT,
            "repeat_total": sum(len(v) for v in REPEATS_BY_MODULE.values()),
            "final_total": len(FINAL_TEXTS),
            "exam": _exam_status(request.user) if request.user.is_authenticated else None,
        },
    )


@require_GET
def explanation(request):
    return render(
        request,
        "course/explanation.html",
        {
            "norm": _exam_norm(),
            "exam_count": len(EXAM),
            "module_count": len(MODULES),
            "moment_count": MOMENT_COUNT,
            "total_steps": len(STEPS),
            "new_key_steps": sum(1 for step in STEPS if tempo_goal(step) is None),
            "tempo_steps": sum(1 for step in STEPS if tempo_goal(step) is not None),
            "goal_percent": guidance.GOAL_PERCENT,
            "tempo_goals": guidance.ROUTE_TEMPO_GOALS.items(),
            "star_thresholds": STAR_THRESHOLDS,
            "repeat_total": sum(len(v) for v in REPEATS_BY_MODULE.values()),
            "final_total": len(FINAL_TEXTS),
        },
    )


def _finger_context(exercise, known, new):
    chars = set(exercise.text)
    mapping = {}
    for char in chars:
        if char in KEY_FINGERS or char in SHIFT_HELP or (char.isalpha() and char.isupper()):
            mapping[char] = finger_help(char)
    if new and all(char.isupper() for char in new):
        letters = " ".join(new)
        left = KEY_FINGERS[new[0].lower()][0] == "linkerhand"
        listed = [
            f"Hoofdletters {letters}: houd met je {'rechter' if left else 'linker'} pink de "
            f"{'rechter' if left else 'linker'} Shift ingedrukt (de andere hand dan de letter). "
            "Tik de letter met dezelfde vinger als altijd en laat dan Shift los."
        ]
    elif new:
        listed = [finger_help(char) for char in new]
    else:
        listed = [
            finger_help(char)
            for char in sorted(mapping, key=lambda c: (c == " ", c.lower(), c))
            if not char.isupper()
        ]
        if any(char.isupper() for char in mapping):
            listed.append(
                "Hoofdletters: houd Shift ingedrukt met je andere hand dan de letter, "
                "dus rechter Shift voor links en linker Shift voor rechts."
            )
    return {
        "finger_map": mapping,
        "finger_list": listed,
        "new_letters": new,
        "keyboard": keyboard_for(known, new),
        "kb_map": key_map(chars),
    }


def _other_repeat(practice):
    siblings = [p for p in PRACTICE if p.kind == practice.kind and p.module == practice.module]
    others = [p for p in siblings if p.slug != practice.slug]
    if others:
        index = [p.slug for p in siblings].index(practice.slug)
        return siblings[(index + 1) % len(siblings)]
    pool = [p for p in PRACTICE if p.kind == practice.kind and p.slug != practice.slug]
    return pool[0] if pool else None


def _exam_status(user):
    """Stand van de eindopdracht voor deze gebruiker: ingang, vergrendeling en diploma."""
    info = {
        "status": "guest",
        "can_start": False,
        "remaining": len(STEPS),
        "diploma": None,
        "diploma_url": reverse("diploma"),
        "norm": _exam_norm(),
    }
    if not user.is_authenticated:
        return info
    info["diploma"] = exams.diploma(user)
    if not _can_save(user):
        info["status"] = "unverified"
        return info
    state = _route_state(user)
    passed = sum(1 for value in state["states"].values() if value not in guidance.GATING_STATES)
    info["remaining"] = state["total"] - passed
    info["can_start"] = state["all_done"]
    if info["diploma"]:
        info["status"] = "earned"
    else:
        info["status"] = "available" if state["all_done"] else "locked"
    return info


def _render_exam_locked(request, info):
    return render(request, "course/exam_locked.html", {"exam": info, "norm": _exam_norm()})


def _exam_norm():
    return {"percent": guidance.GOAL_PERCENT, "wpm": guidance.EXAM_TEMPO_GOAL}


@require_GET
def exam_start(request):
    info = _exam_status(request.user)
    if not info["can_start"]:
        return _render_exam_locked(request, info)
    return exercise_detail(request, exams.next_exam(request.user).slug)


@login_required
@require_GET
def diploma(request):
    earned = exams.diploma(request.user)
    context = {"exam": _exam_status(request.user), "norm": _exam_norm(), "earned": earned}
    if earned:
        first, best = earned["first"], earned["best"]
        context["first"] = first
        context["best"] = best if best["attempt"].pk != first["attempt"].pk else None
    return render(request, "course/diploma.html", context)


@require_GET
def exercise_detail(request, slug):
    exercise = lookup(slug)
    if exercise is None:
        raise Http404("Onbekende oefening")
    if isinstance(exercise, Exam):
        info = _exam_status(request.user)
        if not info["can_start"]:
            return _render_exam_locked(request, info)
        last = exams.exam_attempts(request.user).last()
        if last is not None and last.exercise_slug == slug:
            return redirect("exam_start")
    context = {
        "exercise": exercise,
        "next_exercise": next_exercise(slug),
        "can_save": _can_save(request.user),
        "star_thresholds": STAR_THRESHOLDS,
        "step": None,
        "practice": None,
        "exam": None,
    }
    config = {
        **guidance.public_rules(),
        "guided": False,
        "tempo": False,
        "exam": False,
        "tempoReference": None,
        "tempoGoal": None,
        "initial": None,
        "advanceUrl": None,
        "continueUrl": None,
    }
    if isinstance(exercise, Exam):
        context.update(
            exam=exercise,
            next_exercise=None,
            norm=_exam_norm(),
            **_finger_context(exercise, keys_through_module(6), []),
        )
        config.update(
            exam=True,
            examTempo=guidance.EXAM_TEMPO_GOAL,
            diplomaUrl=reverse("diploma"),
            examUrl=reverse("exam_start"),
        )
    elif isinstance(exercise, Step):
        blocking = _blocking_step(request.user, exercise)
        if blocking is not None:
            messages.info(
                request,
                f"Eerst nog even de opdracht ‘{blocking.title}’ opnieuw proberen. "
                "Haal eerst het doel van die opdracht; dan kun je verder. "
                "Stoppen, herhalen en losse oefeningen mogen altijd.",
            )
            return redirect("exercise", slug=blocking.slug)
        moment = moment_of(exercise)
        following = step_after(exercise)
        last_in_moment = exercise.position == len(moment.steps)
        known = known_keys_through(exercise)
        new = new_keys_of(exercise)
        review = None
        if last_in_moment and following is not None and following.module > exercise.module:
            review = REPEATS_BY_MODULE[exercise.module][0]
        context.update(
            step=exercise,
            module=MODULE_BY_NUMBER[exercise.module],
            moment=moment,
            moment_total=len(moment.steps),
            next_exercise=None if last_in_moment else following,
            next_moment_step=following if last_in_moment else None,
            last_in_module=following is None,
            module_ends=following is None or following.module > exercise.module,
            review_practice=review,
            plain_note=uses_plain_text_note(exercise),
            **_finger_context(exercise, known, new),
        )
        forward = context["next_exercise"] or context["next_moment_step"]
        step_goal = tempo_goal(exercise)
        initial = guidance.step_state([], tempo_goal=step_goal)
        if context["can_save"]:
            initial = _step_states(request.user, {slug}).get(slug) or initial
        config.update(
            guided=True,
            initial=initial,
            tempoGoal=step_goal,
            advanceUrl=reverse("advance_step", args=[slug]),
            continueUrl=reverse("exercise", args=[forward.slug]) if forward else reverse("home"),
            earlierSteps=[]
            if context["can_save"]
            else [
                {
                    "slug": s.slug,
                    "title": s.title,
                    "url": reverse("exercise", args=[s.slug]),
                    "strict": tempo_goal(s) is not None,
                }
                for s in STEPS[: ROUTE_INDEX[slug]]
            ],
        )
        context["guided_state"] = initial
        context["tempo_goal"] = step_goal
    elif isinstance(exercise, Practice):
        known = keys_through_module(exercise.module) if exercise.kind == "repeat" else None
        if known is None:
            known = keys_through_module(6)
        state = _route_state(request.user)
        context.update(
            practice=exercise,
            next_exercise=_other_repeat(exercise),
            suggestion=state["next"] if state else None,
            **_finger_context(exercise, known, []),
        )
        if exercise.kind == "final":
            config["tempo"] = True
            if context["can_save"]:
                snapshot = _tempo_snapshot(request.user, slug)
                context["tempo_reference"] = snapshot["wpm"] if snapshot else None
                config["tempoReference"] = snapshot
    context["guided_config"] = config
    return render(request, "course/exercise.html", context)


@require_GET
def practice_hub(request):
    counts = _practice_counts(request.user)
    best = _best_stars(request.user)
    groups = []
    for module in MODULES:
        groups.append(
            {
                "module": module,
                "items": [
                    {"practice": p, "count": counts.get(p.slug), "best": best.get(p.slug)}
                    for p in REPEATS_BY_MODULE[module.number]
                ],
            }
        )
    can_save = _can_save(request.user)
    finals = [
        {
            "practice": p,
            "count": counts.get(p.slug),
            "best": best.get(p.slug),
            "length": len(p.text),
            "tempo": _tempo_reference(request.user, p.slug)
            if can_save and counts.get(p.slug)
            else None,
        }
        for p in FINAL_TEXTS
    ]
    state = _route_state(request.user)
    return render(
        request,
        "course/practice.html",
        {"groups": groups, "finals": finals, "state": state, "can_save": can_save},
    )


def _parse_result(request, exercise):
    if len(request.body) > MAX_BODY_BYTES:
        raise ValueError("Verzoek te groot")
    try:
        data = json.loads(request.body)
    except (ValueError, UnicodeDecodeError) as exc:
        raise ValueError("Ongeldige JSON") from exc
    is_exam = isinstance(exercise, Exam)
    required = {"active_ms", "correct", "errors", "attempt_id"} | ({"paused"} if is_exam else set())
    allowed = required if is_exam else required | {"reference_id"}
    if not isinstance(data, dict) or not required <= set(data) <= allowed:
        raise ValueError("Onverwachte velden. Vernieuw de pagina en probeer opnieuw.")
    values = {}
    if is_exam:
        if not isinstance(data["paused"], bool):
            raise ValueError("paused moet waar of onwaar zijn")
        values["paused"] = data["paused"]
    for key in ("active_ms", "correct", "errors"):
        value = data[key]
        if isinstance(value, bool) or not isinstance(value, int):
            raise ValueError(f"{key} moet een geheel getal zijn")
        values[key] = value
    if not 1 <= values["active_ms"] <= MAX_ACTIVE_MS:
        raise ValueError("Ongeldige oefentijd")
    if values["correct"] != len(exercise.text):
        raise ValueError("Oefening is niet afgerond")
    if not 0 <= values["errors"] <= MAX_ERRORS:
        raise ValueError("Ongeldig aantal fouten")
    raw_id = data["attempt_id"]
    try:
        values["attempt_id"] = uuid.UUID(raw_id)
        if not isinstance(raw_id, str) or str(values["attempt_id"]) != raw_id:
            raise ValueError
    except (ValueError, AttributeError, TypeError) as exc:
        raise ValueError("Ongeldig poging-id") from exc
    reference_id = data.get("reference_id")
    if reference_id is not None and (
        isinstance(reference_id, bool) or not isinstance(reference_id, int)
    ):
        raise ValueError("Ongeldige tempo-referentie")
    values["reference_id"] = reference_id
    return values


def _reference_wpm(user, exercise, reference_id):
    """Tempo van de door de pagina genoemde referentiepoging; alleen eigen, geschikte pogingen."""
    if reference_id is None:
        return None
    is_final = isinstance(exercise, Practice) and exercise.kind == "final"
    reference = (
        Attempt.objects.filter(pk=reference_id, user=user, exercise_slug=exercise.slug).first()
        if is_final
        else None
    )
    wpm = reference.tempo_wpm if reference else None
    if wpm is None:
        raise ValueError("Ongeldige tempo-referentie")
    return wpm


def _guidance_payload(user, exercise):
    if not isinstance(exercise, Step):
        return None
    return _step_states(user, {exercise.slug}).get(exercise.slug) or guidance.step_state(
        [], tempo_goal=tempo_goal(exercise)
    )


def _goal_payload(attempt, exercise):
    """Beoordeling van één opgeslagen poging; het moduletempo telt alleen bij nieuw beleid."""
    if not isinstance(exercise, Step):
        return None
    goal = tempo_goal(exercise) if attempt.goal_version >= guidance.GOAL_VERSION else None
    return guidance.attempt_goal(
        attempt.correct_keystrokes, attempt.error_keystrokes, attempt.active_ms, goal
    )


def _exam_payload(user, attempt):
    outcome = exams.outcome_of(attempt)
    earned = exams.diploma(user)
    return {
        **outcome,
        "diploma_earned": earned is not None,
        "diploma_url": reverse("diploma"),
        "first_pass": earned is not None and earned["first"]["attempt"].pk == attempt.pk,
    }


def _result_payload(user, attempt, exercise, duplicate):
    tempo = None
    next_reference = None
    if isinstance(exercise, Practice) and exercise.kind == "final":
        next_reference = _tempo_snapshot(user, exercise.slug)
        tempo = guidance.tempo_outcome(
            attempt.correct_keystrokes,
            attempt.error_keystrokes,
            attempt.target_length,
            attempt.active_ms,
            attempt.tempo_reference_wpm,
        )
    goal = _goal_payload(attempt, exercise)
    return {
        "saved": True,
        "duplicate": duplicate,
        "goal_met": goal["met"] if goal else attempt.goal_met,
        "goal": goal,
        "guidance": _guidance_payload(user, exercise),
        "tempo": tempo,
        "tempo_reference": next_reference,
        "exam": _exam_payload(user, attempt) if isinstance(exercise, Exam) else None,
    }


@require_POST
def save_result(request, slug):
    exercise = lookup(slug)
    if exercise is None:
        return JsonResponse({"saved": False, "error": "Onbekende oefening."}, status=404)
    if not _can_save(request.user):
        return JsonResponse(
            {"saved": False, "error": "Meld je aan met een bevestigd e-mailadres om op te slaan."},
            status=403,
        )
    try:
        values = _parse_result(request, exercise)
    except ValueError as exc:
        return JsonResponse({"saved": False, "error": str(exc)}, status=400)
    attempt = Attempt.objects.filter(user=request.user, attempt_id=values["attempt_id"]).first()
    duplicate = attempt is not None
    if attempt is None:
        if isinstance(exercise, Exam) and not _exam_status(request.user)["can_start"]:
            return JsonResponse(
                {
                    "saved": False,
                    "error": "De eindopdracht is er pas na de hele oefenroute.",
                },
                status=403,
            )
        try:
            reference_wpm = _reference_wpm(request.user, exercise, values.get("reference_id"))
        except ValueError as exc:
            return JsonResponse({"saved": False, "error": str(exc)}, status=400)
        try:
            with transaction.atomic():
                attempt = Attempt.objects.create(
                    user=request.user,
                    exercise_slug=exercise.slug,
                    active_ms=values["active_ms"],
                    correct_keystrokes=values["correct"],
                    error_keystrokes=values["errors"],
                    target_length=len(exercise.text),
                    attempt_id=values["attempt_id"],
                    goal_version=guidance.GOAL_VERSION,
                    tempo_reference_wpm=reference_wpm,
                    paused=values.get("paused", False),
                )
        except IntegrityError:
            attempt = Attempt.objects.get(user=request.user, attempt_id=values["attempt_id"])
            duplicate = True
    if duplicate and (
        attempt.exercise_slug != exercise.slug
        or (attempt.active_ms, attempt.correct_keystrokes, attempt.error_keystrokes, attempt.paused)
        != (
            values["active_ms"],
            values["correct"],
            values["errors"],
            values.get("paused", False),
        )
    ):
        return JsonResponse(
            {"saved": False, "error": "Dit poging-id hoort bij een andere poging."}, status=409
        )
    payload = _result_payload(request.user, attempt, exercise, duplicate)
    return JsonResponse(payload, status=200 if duplicate else 201)


@require_POST
def advance_step(request, slug):
    step = STEP_BY_SLUG.get(slug)
    if step is None:
        return JsonResponse({"saved": False, "error": "Onbekende routeopdracht."}, status=404)
    if not _can_save(request.user):
        return JsonResponse(
            {"saved": False, "error": "Meld je aan met een bevestigd e-mailadres om op te slaan."},
            status=403,
        )
    info = _guidance_payload(request.user, step)
    if info["state"] == "choice":
        RouteAdvance.objects.get_or_create(user=request.user, exercise_slug=slug)
        info = _guidance_payload(request.user, step)
    elif info["state"] not in guidance.PASSED_STATES:
        retry = (
            "Bij deze opdracht horen twee doelen en je kunt ze niet overslaan: oefen opnieuw."
            if info["tempo_goal"]
            else "Probeer deze opdracht eerst nog één keer helemaal opnieuw."
        )
        return JsonResponse({"saved": False, "error": retry, "guidance": info}, status=409)
    return JsonResponse({"saved": True, "guidance": info})


def _goal_text(attempt):
    """Korte doeltekst per poging; oude pogingen beloven geen gecombineerd doel."""
    if attempt.goal_version < guidance.GOAL_VERSION_ACCURACY:
        return None
    step = STEP_BY_SLUG[attempt.exercise_slug]
    if tempo_goal(step) is None:
        return "doel gehaald" if attempt.goal_met else "doel nog niet gehaald"
    if attempt.goal_version < guidance.GOAL_VERSION:
        return (
            "nauwkeurigheidsdoel gehaald"
            if attempt.goal_met
            else "nauwkeurigheidsdoel niet gehaald"
        )
    goal = _goal_payload(attempt, step)
    if goal["met"]:
        return "beide doelen gehaald"
    if goal["accuracy_met"]:
        return "nauwkeurig, tempodoel nog niet gehaald"
    return "nauwkeurigheidsdoel nog niet gehaald"


@login_required
@require_GET
def progress(request):
    attempts = list(Attempt.objects.filter(user=request.user)[:30])
    titles = {e.slug: e.title for e in EXERCISES}
    titles.update(
        {step.slug: f"Module {step.module} · moment {step.moment} · {step.title}" for step in STEPS}
    )
    titles.update(
        {
            p.slug: (
                f"Herhalen · module {p.module} · {p.title}"
                if p.kind == "repeat"
                else f"Eindtekst · {p.title}"
            )
            for p in PRACTICE
        }
    )
    final_slugs = {p.slug for p in FINAL_TEXTS}
    titles.update({e.slug: f"Eindopdracht · {e.title}" for e in EXAM})
    for attempt in attempts:
        attempt.title = titles.get(attempt.exercise_slug, attempt.exercise_slug)
        attempt.is_route = attempt.exercise_slug in ROUTE_INDEX
        attempt.goal_text = _goal_text(attempt) if attempt.is_route else None
        attempt.tempo = attempt.tempo_wpm if attempt.exercise_slug in final_slugs else None
    total = Attempt.objects.filter(user=request.user).count()
    reset_modules = [
        {"module": module, "attempts": _reset_scope(request.user, module)[0].count()}
        for module in MODULES
    ]
    return render(
        request,
        "course/progress.html",
        {
            "attempts": attempts,
            "total": total,
            "reset_modules": reset_modules,
            "reset_any": bool(total or RouteAdvance.objects.filter(user=request.user).exists()),
            "state": _route_state(request.user),
            "exam": _exam_status(request.user),
            "modules": MODULES,
        },
    )


@require_GET
def privacy(request):
    return render(request, "course/privacy.html")


def _reset_scope(user, module=None):
    """Te wissen pogingen en vervolgkeuzes van deze gebruiker: alles, of één module.

    Een module is de routestappen plus de herhaalteksten van die module. Losse proefoefeningen,
    de lange teksten en de eindopdracht horen bij geen module; die gaan alleen mee bij een
    totale reset."""
    attempts = Attempt.objects.filter(user=user)
    advances = RouteAdvance.objects.filter(user=user)
    if module is not None:
        step_slugs = [step.slug for step in module.steps]
        repeat_slugs = [p.slug for p in REPEATS_BY_MODULE[module.number]]
        attempts = attempts.filter(exercise_slug__in=step_slugs + repeat_slugs)
        advances = advances.filter(exercise_slug__in=step_slugs)
    return attempts, advances


def _reset_progress(request, module_number=None):
    module = None
    if module_number is not None:
        module = MODULE_BY_NUMBER.get(module_number)
        if module is None:
            raise Http404("Onbekende module")
    attempts, advances = _reset_scope(request.user, module)
    if request.method == "POST":
        with transaction.atomic():
            removed_attempts, _ = attempts.delete()
            removed_advances, _ = advances.delete()
        if removed_attempts or removed_advances:
            what = f"Module {module.number} · {module.title}" if module else "Je voortgang"
            messages.success(
                request,
                f"{what} is gewist. Je account blijft bestaan en je kunt weer opnieuw beginnen.",
            )
        else:
            messages.info(request, "Er was niets te wissen.")
        return redirect("home")
    attempt_count, advance_count = attempts.count(), advances.count()
    kept = Attempt.objects.filter(user=request.user).count() - attempt_count if module else 0
    return render(
        request,
        "course/reset_progress.html",
        {
            "module": module,
            "attempt_count": attempt_count,
            "advance_count": advance_count,
            "empty": not (attempt_count or advance_count),
            "kept_count": kept,
            "has_diploma": exams.diploma(request.user) is not None,
            "exam_attempts": exams.exam_attempts(request.user).count(),
            "action": reverse("reset_module", args=[module.number])
            if module
            else reverse("reset_progress"),
        },
    )


@login_required
@require_http_methods(["GET", "POST"])
def reset_progress(request):
    return _reset_progress(request)


@login_required
@require_http_methods(["GET", "POST"])
def reset_module(request, module):
    return _reset_progress(request, module)


@login_required
@require_http_methods(["GET", "POST"])
def delete_account(request):
    if request.method == "POST":
        if not request.user.check_password(request.POST.get("password", "")):
            messages.error(request, "Dat wachtwoord klopt niet. Je account is niet verwijderd.")
            return render(request, "course/delete_account.html", status=400)
        user = request.user
        logout(request)
        user.delete()
        messages.success(request, "Je account en alle bewaarde resultaten zijn verwijderd.")
        return redirect("home")
    return render(request, "course/delete_account.html")


@require_GET
def healthz(request):
    try:
        with connection.cursor() as cursor:
            cursor.execute("SELECT 1")
            cursor.fetchone()
    except Exception:
        logger.exception("Healthcheck mislukt")
        return HttpResponse("database niet bereikbaar", status=503, content_type="text/plain")
    return HttpResponse("ok", content_type="text/plain")
