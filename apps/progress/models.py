from django.conf import settings
from django.db import models


class BodyMetric(models.Model):
    user = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name="body_metrics")
    date = models.DateField()
    weight_kg = models.DecimalField(max_digits=5, decimal_places=1, null=True, blank=True)
    body_fat_pct = models.DecimalField(max_digits=4, decimal_places=1, null=True, blank=True)
    chest_cm = models.DecimalField(max_digits=5, decimal_places=1, null=True, blank=True)
    waist_cm = models.DecimalField(max_digits=5, decimal_places=1, null=True, blank=True)
    hips_cm = models.DecimalField(max_digits=5, decimal_places=1, null=True, blank=True)
    arms_cm = models.DecimalField(max_digits=5, decimal_places=1, null=True, blank=True)
    thighs_cm = models.DecimalField(max_digits=5, decimal_places=1, null=True, blank=True)
    photo = models.ImageField(upload_to="progress/", blank=True)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ("date",)
        constraints = [models.UniqueConstraint(fields=("user", "date"), name="unique_metric_per_day")]
        indexes = [models.Index(fields=("user", "date"))]

    def __str__(self):
        return f"{self.user} - {self.date}"


class Goal(models.Model):
    class Type(models.TextChoices):
        WEIGHT = "weight", "Target weight"
        BODY_FAT = "body_fat", "Body fat"
        WORKOUTS = "workouts", "Workouts completed"
        MEASUREMENT = "measurement", "Measurement"

    user = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name="goals")
    type = models.CharField(max_length=20, choices=Type.choices)
    target_value = models.DecimalField(max_digits=7, decimal_places=1)
    target_date = models.DateField()
    achieved = models.BooleanField(default=False)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ("achieved", "target_date")
        indexes = [models.Index(fields=("user", "achieved"))]

    @property
    def label(self):
        return self.get_type_display()

    def __str__(self):
        return f"{self.user} - {self.label}"
