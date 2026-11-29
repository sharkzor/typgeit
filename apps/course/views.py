import json
import logging

from allauth.account.utils import has_verified_email
from django.contrib import messages
from django.contrib.auth import logout
from django.contrib.auth.decorators import login_required
from django.db import connection
from django.db.models import Count, Max
from django.http import Http404, HttpResponse, JsonResponse
from django.shortcuts import redirect, render
from django.views.decorators.http import require_GET, require_http_methods, require_POST

from .curriculum import KEY_FINGERS, SHIFT_HELP, finger_help
from .exercises import EXERCISES, next_exercise
from .keyboard import key_map, keyboard_for
from .models import Attempt
from .ratings import STAR_THRESHOLDS
from .route import (
    FINAL_TEXTS,
    MODULE_BY_NUMBER,
    MODULES,
    MOMENT_COUNT,
    PRACTICE,
    PRACTICE_BY_SLUG,
    REPEATS_BY_MODULE,
    ROUTE_INDEX,
    STEPS,
    Practice,
    Step,
    keys_through_module,
    known_keys_through,
    lookup,
    moment_of,
    new_keys_of,
    route_progress,
    step_after,
    uses_plain_text_note,
)

logger = logging.getLogger(__name__)

MAX_BODY_BYTES = 1024
MAX_ACTIVE_MS = 60 * 60 * 1000
MAX_ERRORS = 2000


def _can_save(user):
    return user.is_authenticated and has_verified_email(user)


def _route_state(user):
    """Alleen voor een ingelogde gebruiker; gasten krijgen geen bewaarde voortgang."""
    if not user.is_authenticated:
        return None
    slugs = Attempt.objects.filter(user=user, exercise_slug__in=ROUTE_INDEX).values_list(
        "exercise_slug", flat=True
    )
    return route_progress(set(slugs))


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
    items = [{"exercise": e, "stats": stats.get(e.slug)} for e in EXERCISES]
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
                                "is_next": state is not None and state["next"] is step,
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
            "total_steps": len(STEPS),
            "moment_count": MOMENT_COUNT,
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


@require_GET
def exercise_detail(request, slug):
    exercise = lookup(slug)
    if exercise is None:
        raise Http404("Onbekende oefening")
    context = {
        "exercise": exercise,
        "next_exercise": next_exercise(slug),
        "can_save": _can_save(request.user),
        "star_thresholds": STAR_THRESHOLDS,
        "step": None,
        "practice": None,
    }
    if isinstance(exercise, Step):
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
    return render(request, "course/exercise.html", context)


@require_GET
def practice_hub(request):
    counts = _practice_counts(request.user)
    groups = []
    for module in MODULES:
        groups.append(
            {
                "module": module,
                "items": [
                    {"practice": p, "count": counts.get(p.slug)}
                    for p in REPEATS_BY_MODULE[module.number]
                ],
            }
        )
    finals = [
        {"practice": p, "count": counts.get(p.slug), "length": len(p.text)} for p in FINAL_TEXTS
    ]
    state = _route_state(request.user)
    return render(
        request,
        "course/practice.html",
        {"groups": groups, "finals": finals, "state": state},
    )


def _parse_result(request, exercise):
    if len(request.body) > MAX_BODY_BYTES:
        raise ValueError("Verzoek te groot")
    try:
        data = json.loads(request.body)
    except (ValueError, UnicodeDecodeError) as exc:
        raise ValueError("Ongeldige JSON") from exc
    if not isinstance(data, dict) or set(data) != {"active_ms", "correct", "errors"}:
        raise ValueError("Onverwachte velden")
    values = {}
    for key in data:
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
    return values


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
    Attempt.objects.create(
        user=request.user,
        exercise_slug=exercise.slug,
        active_ms=values["active_ms"],
        correct_keystrokes=values["correct"],
        error_keystrokes=values["errors"],
        target_length=len(exercise.text),
    )
    return JsonResponse({"saved": True}, status=201)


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
    for attempt in attempts:
        attempt.title = titles.get(attempt.exercise_slug, attempt.exercise_slug)
    total = Attempt.objects.filter(user=request.user).count()
    return render(
        request,
        "course/progress.html",
        {
            "attempts": attempts,
            "total": total,
            "state": _route_state(request.user),
            "modules": MODULES,
        },
    )


@require_GET
def privacy(request):
    return render(request, "course/privacy.html")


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
