from datetime import date, timedelta
from decimal import Decimal

from django.test import TestCase
from django.urls import reverse

from apps.accounts.models import User

from .models import BodyMetric, Goal


class ProgressTests(TestCase):
    def setUp(self):
        self.user = User.objects.create_user(email="progress@example.com", username="progress@example.com", password="StrongPass123!")
        self.other = User.objects.create_user(email="other-progress@example.com", username="other-progress@example.com", password="StrongPass123!")

    def test_member_can_add_metric_and_goal(self):
        self.client.force_login(self.user)
        response = self.client.post(reverse("progress:metric-add"), {"date": "2026-11-04", "weight_kg": "72.5", "body_fat_pct": "18.2", "waist_cm": "81"})
        self.assertRedirects(response, reverse("progress:overview"))
        response = self.client.post(reverse("progress:goal-add"), {"type": "weight", "target_value": "68", "target_date": "2027-01-01"})
        self.assertRedirects(response, reverse("progress:overview"))
        self.assertTrue(BodyMetric.objects.filter(user=self.user, weight_kg=Decimal("72.5")).exists())
        self.assertTrue(Goal.objects.filter(user=self.user, target_value=Decimal("68.0")).exists())

    def test_progress_page_is_private(self):
        metric = BodyMetric.objects.create(user=self.other, date=date(2026, 11, 4), weight_kg=Decimal("80"))
        self.client.force_login(self.user)
        response = self.client.get(reverse("progress:overview"))
        self.assertEqual(response.status_code, 200)
        self.assertNotContains(response, "80")
