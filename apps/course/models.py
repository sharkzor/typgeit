from django.conf import settings
from django.core.validators import MaxValueValidator, MinValueValidator
from django.db import models

from . import guidance
from .ratings import accuracy_percent, stars_for_accuracy


class Attempt(models.Model):
    """Eén afgeronde oefenpoging. Slaat alleen tellers op, nooit getypte tekst."""

    user = models.ForeignKey(
        settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name="attempts"
    )
    exercise_slug = models.SlugField(max_length=64)
    created_at = models.DateTimeField(auto_now_add=True)
    active_ms = models.PositiveIntegerField(validators=[MinValueValidator(1)])
    correct_keystrokes = models.PositiveIntegerField()
    error_keystrokes = models.PositiveIntegerField(validators=[MaxValueValidator(2000)])
    target_length = models.PositiveIntegerField()
    # Door de browser gekozen id per voltooide poging; een herhaalde opslag levert dezelfde rij op.
    attempt_id = models.UUIDField(null=True, blank=True, editable=False)
    # 0 = oude poging zonder beoordeling, 1 = alleen 90% nauwkeurigheid (004), 2 = beleid van 005.
    goal_version = models.PositiveSmallIntegerField(default=0)
    # Tempo van de referentiepoging die bij het begin van deze poging gold (alleen lange teksten).
    tempo_reference_wpm = models.PositiveSmallIntegerField(null=True, blank=True)
    # Alleen eindopdracht: er was minstens één pauze (telt dan niet voor het diploma).
    paused = models.BooleanField(default=False)

    class Meta:
        ordering = ["-created_at", "-id"]
        indexes = [models.Index(fields=["user", "-created_at"])]
        constraints = [
            models.UniqueConstraint(
                fields=["user", "attempt_id"], name="unique_attempt_id_per_user"
            )
        ]

    def __str__(self):
        return f"{self.exercise_slug} ({self.created_at:%Y-%m-%d})"

    @property
    def accuracy(self):
        return accuracy_percent(self.correct_keystrokes, self.error_keystrokes)

    @property
    def stars(self):
        return stars_for_accuracy(self.accuracy)

    @property
    def active_seconds(self):
        return round(self.active_ms / 1000, 1)

    @property
    def goal_met(self):
        """Alleen het nauwkeurigheidsdoel; None voor een oude poging zonder beoordeling."""
        if self.goal_version < guidance.GOAL_VERSION_ACCURACY:
            return None
        return guidance.goal_met(self.correct_keystrokes, self.error_keystrokes)

    @property
    def tempo_wpm(self):
        return guidance.tempo_wpm(
            self.correct_keystrokes, self.error_keystrokes, self.target_length, self.active_ms
        )


class RouteAdvance(models.Model):
    """De bewuste keuze 'Toch verder, later oefenen' na twee lage pogingen op een routestap."""

    user = models.ForeignKey(
        settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name="route_advances"
    )
    exercise_slug = models.SlugField(max_length=64)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        constraints = [
            models.UniqueConstraint(
                fields=["user", "exercise_slug"], name="unique_route_advance_per_user_step"
            )
        ]

    def __str__(self):
        return f"{self.exercise_slug} (verder)"
