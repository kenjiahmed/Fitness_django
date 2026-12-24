from datetime import timedelta
from decimal import Decimal

from django.conf import settings
from django.db import models
from django.utils import timezone


class Plan(models.Model):
    name = models.CharField(max_length=80)
    slug = models.SlugField(unique=True)
    price = models.DecimalField(max_digits=8, decimal_places=2)
    duration_days = models.PositiveIntegerField(default=30)
    description = models.TextField()
    features = models.JSONField(default=list)
    is_active = models.BooleanField(default=True)
    is_featured = models.BooleanField(default=False)

    class Meta:
        ordering = ("price",)

    def __str__(self):
        return self.name


class Subscription(models.Model):
    class Status(models.TextChoices):
        ACTIVE = "active", "Active"
        EXPIRED = "expired", "Expired"
        CANCELLED = "cancelled", "Cancelled"
        PAUSED = "paused", "Paused"

    user = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name="subscriptions")
    plan = models.ForeignKey(Plan, on_delete=models.PROTECT, related_name="subscriptions")
    start_date = models.DateField(default=timezone.localdate)
    end_date = models.DateField()
    status = models.CharField(max_length=20, choices=Status.choices, default=Status.ACTIVE)
    auto_renew = models.BooleanField(default=True)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ("-end_date",)
        indexes = [models.Index(fields=("user", "status")), models.Index(fields=("end_date", "status"))]

    @property
    def days_left(self):
        return max((self.end_date - timezone.localdate()).days, 0)

    @property
    def is_current(self):
        return self.status == self.Status.ACTIVE and self.end_date >= timezone.localdate()

    @classmethod
    def for_plan(cls, user, plan):
        start = timezone.localdate()
        return cls.objects.create(user=user, plan=plan, start_date=start, end_date=start + timedelta(days=plan.duration_days))

    def __str__(self):
        return f"{self.user} - {self.plan}"


class Payment(models.Model):
    class Method(models.TextChoices):
        CASH = "cash", "Cash"
        CARD_MOCK = "card_mock", "Mock card"

    subscription = models.ForeignKey(Subscription, on_delete=models.CASCADE, related_name="payments")
    amount = models.DecimalField(max_digits=8, decimal_places=2, default=Decimal("0.00"))
    method = models.CharField(max_length=20, choices=Method.choices, default=Method.CARD_MOCK)
    paid_at = models.DateTimeField(auto_now_add=True)
    reference = models.CharField(max_length=40, unique=True)

    def __str__(self):
        return self.reference
