from django.test import TestCase
from django.urls import reverse

from apps.accounts.models import User

from .models import CheckIn, MemberQR


class AttendanceTests(TestCase):
    def setUp(self):
        self.member = User.objects.create_user(email="member@attendance.test", username="member@attendance.test", password="StrongPass123!")
        self.staff = User.objects.create_user(email="staff@attendance.test", username="staff@attendance.test", password="StrongPass123!", role=User.Role.ADMIN)

    def test_user_creation_creates_qr_and_member_can_view_png(self):
        qr = MemberQR.objects.get(user=self.member)
        self.client.force_login(self.member)
        response = self.client.get(reverse("attendance:qr-image"))
        self.assertEqual(response.status_code, 200)
        self.assertEqual(response["Content-Type"], "image/png")
        self.assertGreater(len(response.content), 100)
        self.assertTrue(str(qr.token).encode() not in response.content)

    def test_staff_scanner_creates_checkin(self):
        qr = MemberQR.objects.get(user=self.member)
        self.client.force_login(self.staff)
        response = self.client.post(reverse("attendance:scanner"), {"token": str(qr.token)})
        self.assertEqual(response.status_code, 200)
        self.assertTrue(CheckIn.objects.filter(user=self.member, checked_by=self.staff).exists())

    def test_member_cannot_open_scanner(self):
        self.client.force_login(self.member)
        response = self.client.get(reverse("attendance:scanner"))
        self.assertEqual(response.status_code, 403)
