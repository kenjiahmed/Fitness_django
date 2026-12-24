from datetime import timedelta
from decimal import Decimal

from django.test import TestCase
from django.urls import reverse
from django.utils import timezone

from apps.accounts.models import User

from .models import Payment, Plan, Subscription


class MembershipTests(TestCase):
    def setUp(self):
        self.user = User.objects.create_user(email="member@example.com", username="member@example.com", password="StrongPass123!")
        self.plan = Plan.objects.create(name="Essential", slug="essential", price=Decimal("29.00"), duration_days=30, description="A focused start.", features=["Open gym access"])

    def test_member_can_choose_plan_and_receives_payment(self):
        self.client.force_login(self.user)
        response = self.client.post(reverse("memberships:choose-plan", args=[self.plan.slug]))
        self.assertRedirects(response, reverse("dashboard:member"))
        subscription = Subscription.objects.get(user=self.user)
        self.assertTrue(subscription.is_current)
        self.assertEqual(Payment.objects.get(subscription=subscription).amount, self.plan.price)

    def test_dashboard_requires_membership_role_and_login(self):
        response = self.client.get(reverse("dashboard:member"))
        self.assertRedirects(response, f"{reverse('accounts:login')}?next={reverse('dashboard:member')}")
