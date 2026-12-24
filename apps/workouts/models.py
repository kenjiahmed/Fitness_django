from django.conf import settings
from django.db import models
from django.utils import timezone


class Exercise(models.Model):
    class Difficulty(models.TextChoices):
        BEGINNER = "beginner", "Beginner"
        INTERMEDIATE = "intermediate", "Intermediate"
        ADVANCED = "advanced", "Advanced"

    name = models.CharField(max_length=120)
    muscle_group = models.CharField(max_length=60)
    equipment = models.CharField(max_length=80, blank=True)
    difficulty = models.CharField(max_length=20, choices=Difficulty.choices, default=Difficulty.BEGINNER)
    video_url = models.URLField(blank=True)
    image = models.ImageField(upload_to="exercises/", blank=True)
    instructions = models.TextField()

    class Meta:
        ordering = ("name",)
        indexes = [models.Index(fields=("muscle_group", "difficulty"))]

    def __str__(self):
        return self.name


class WorkoutPlan(models.Model):
    title = models.CharField(max_length=120)
    description = models.TextField(blank=True)
    trainer = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.SET_NULL, null=True, blank=True, related_name="created_workout_plans")
    member = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, null=True, blank=True, related_name="workout_plans")
    goal = models.CharField(max_length=40, blank=True)
    weeks = models.PositiveSmallIntegerField(default=4)
    is_template = models.BooleanField(default=False)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ("-created_at",)

    def __str__(self):
        return self.title


class WorkoutDay(models.Model):
    plan = models.ForeignKey(WorkoutPlan, on_delete=models.CASCADE, related_name="days")
    weekday = models.PositiveSmallIntegerField(default=1)
    title = models.CharField(max_length=120)
    order = models.PositiveSmallIntegerField(default=0)

    class Meta:
        ordering = ("order", "weekday")
        unique_together = (("plan", "order"),)

    def __str__(self):
        return f"{self.plan.title}: {self.title}"


class WorkoutItem(models.Model):
    day = models.ForeignKey(WorkoutDay, on_delete=models.CASCADE, related_name="items")
    exercise = models.ForeignKey(Exercise, on_delete=models.PROTECT, related_name="workout_items")
    sets = models.PositiveSmallIntegerField(default=3)
    reps = models.CharField(max_length=30, default="8-12")
    rest_seconds = models.PositiveSmallIntegerField(default=90)
    notes = models.CharField(max_length=255, blank=True)
    order = models.PositiveSmallIntegerField(default=0)

    class Meta:
        ordering = ("order",)


class WorkoutSession(models.Model):
    user = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name="workout_sessions")
    day = models.ForeignKey(WorkoutDay, on_delete=models.PROTECT, related_name="sessions")
    started_at = models.DateTimeField(default=timezone.now)
    finished_at = models.DateTimeField(null=True, blank=True)
    notes = models.TextField(blank=True)

    @property
    def duration_minutes(self):
        end = self.finished_at or timezone.now()
        return max(round((end - self.started_at).total_seconds() / 60), 1)


class SetLog(models.Model):
    session = models.ForeignKey(WorkoutSession, on_delete=models.CASCADE, related_name="set_logs")
    exercise = models.ForeignKey(Exercise, on_delete=models.PROTECT, related_name="set_logs")
    set_number = models.PositiveSmallIntegerField()
    weight_kg = models.DecimalField(max_digits=6, decimal_places=2, null=True, blank=True)
    reps = models.PositiveSmallIntegerField(default=0)
    completed = models.BooleanField(default=False)

    class Meta:
        ordering = ("exercise", "set_number")
        unique_together = (("session", "exercise", "set_number"),)
