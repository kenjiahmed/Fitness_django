import uuid

from django.conf import settings
from django.db import models
from django.utils import timezone


class MemberQR(models.Model):
    user = models.OneToOneField(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name="member_qr")
    token = models.UUIDField(default=uuid.uuid4, unique=True, editable=False)
    regenerated_at = models.DateTimeField(auto_now=True)

    def regenerate(self):
        self.token = uuid.uuid4()
        self.save(update_fields=("token", "regenerated_at"))
        return self


class CheckIn(models.Model):
    class Method(models.TextChoices):
        QR = "qr", "QR code"
        MANUAL = "manual", "Manual"

    user = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name="checkins")
    timestamp = models.DateTimeField(default=timezone.now)
    method = models.CharField(max_length=20, choices=Method.choices, default=Method.QR)
    checked_by = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.SET_NULL, null=True, blank=True, related_name="processed_checkins")

    class Meta:
        ordering = ("-timestamp",)
        indexes = [models.Index(fields=("user", "timestamp")), models.Index(fields=("timestamp",))]

    def __str__(self):
        return f"{self.user} - {self.timestamp:%Y-%m-%d %H:%M}"
