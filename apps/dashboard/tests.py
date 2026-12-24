from datetime import timedelta
from decimal import Decimal

from django.test import TestCase
from django.urls import reverse
from django.utils import timezone

from apps.accounts.models import User
from apps.attendance.models import CheckIn
from apps.memberships.models import Payment, Plan, Subscription


class StaffDashboardTests(TestCase):
    def setUp(self):
        self.admin = User.objects.create_user(email="admin@staff.test", username="admin@staff.test", password="StrongPass123!", role=User.Role.ADMIN)
        self.member = User.objects.create_user(email="member@staff.test", username="member@staff.test", password="StrongPass123!")
        plan = Plan.objects.create(name="Staff Plan", slug="staff-plan", price=Decimal("40.00"), duration_days=30, description="Staff test", features=[])
        subscription = Subscription.for_plan(self.member, plan)
        Payment.objects.create(subscription=subscription, amount=plan.price, reference="STAFF-PAY-1")
        CheckIn.objects.create(user=self.member)

    def test_staff_dashboard_and_csv_are_restricted_and_render(self):
        self.client.force_login(self.admin)
        self.assertEqual(self.client.get(reverse("dashboard:staff")).status_code, 200)
        response = self.client.get(reverse("dashboard:report-csv"))
        self.assertEqual(response.status_code, 200)
        self.assertEqual(response["Content-Type"], "text/csv")
        self.assertIn(b"member@staff.test", response.content)

    def test_member_cannot_open_staff_dashboard(self):
        self.client.force_login(self.member)
        self.assertEqual(self.client.get(reverse("dashboard:staff")).status_code, 403)
