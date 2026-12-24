from datetime import timedelta

from django.conf import settings
from django.db import models
from django.utils import timezone


class GymClass(models.Model):
    title = models.CharField(max_length=120)
    description = models.TextField(blank=True)
    trainer = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.SET_NULL, null=True, blank=True, related_name="gym_classes")
    capacity = models.PositiveSmallIntegerField(default=12)
    start_time = models.DateTimeField()
    duration_min = models.PositiveSmallIntegerField(default=45)
    room = models.CharField(max_length=80, blank=True)
    category = models.CharField(max_length=50, default="Strength")
    is_recurring = models.BooleanField(default=False)

    class Meta:
        ordering = ("start_time",)
        indexes = [models.Index(fields=("start_time", "category"))]

    @property
    def end_time(self):
        return self.start_time + timedelta(minutes=self.duration_min)

    @property
    def booked_count(self):
        if hasattr(self, "booked_total"):
            return self.booked_total
        return self.bookings.filter(status=Booking.Status.BOOKED).count()

    @property
    def spots_left(self):
        return max(self.capacity - self.booked_count, 0)

    def __str__(self):
        return self.title


class Booking(models.Model):
    class Status(models.TextChoices):
        BOOKED = "booked", "Booked"
        WAITLIST = "waitlist", "Waitlist"
        CANCELLED = "cancelled", "Cancelled"
        ATTENDED = "attended", "Attended"

    user = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name="class_bookings")
    gym_class = models.ForeignKey(GymClass, on_delete=models.CASCADE, related_name="bookings")
    status = models.CharField(max_length=20, choices=Status.choices, default=Status.BOOKED)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ("created_at",)
        constraints = [models.UniqueConstraint(fields=("user", "gym_class"), name="unique_user_gym_class")]
        indexes = [models.Index(fields=("gym_class", "status")), models.Index(fields=("user", "status"))]

    def __str__(self):
        return f"{self.user} - {self.gym_class} ({self.status})"
