from math import floor

from django.conf import settings
from django.core.validators import MaxValueValidator, MinValueValidator
from django.db import models

from .ratings import stars_for_accuracy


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

    class Meta:
        ordering = ["-created_at", "-id"]
        indexes = [models.Index(fields=["user", "-created_at"])]

    def __str__(self):
        return f"{self.exercise_slug} ({self.created_at:%Y-%m-%d})"

    @property
    def accuracy(self):
        total = self.correct_keystrokes + self.error_keystrokes
        return floor(100 * self.correct_keystrokes / total + 0.5) if total else None

    @property
    def stars(self):
        return stars_for_accuracy(self.accuracy)

    @property
    def active_seconds(self):
        return round(self.active_ms / 1000, 1)
