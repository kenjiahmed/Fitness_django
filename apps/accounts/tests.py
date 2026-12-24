from django.test import TestCase
from django.urls import reverse

from .models import Profile, User


class AuthenticationTests(TestCase):
    def test_registration_creates_profile(self):
        response = self.client.post(reverse("accounts:register"), {
            "first_name": "Maya",
            "last_name": "Stone",
            "email": "maya@example.com",
            "password1": "StrongPass123!",
            "password2": "StrongPass123!",
        })
        self.assertRedirects(response, reverse("accounts:login"))
        user = User.objects.get(email="maya@example.com")
        self.assertTrue(Profile.objects.filter(user=user).exists())

    def test_login_uses_email_and_profile_requires_authentication(self):
        user = User.objects.create_user(email="member@example.com", username="member@example.com", password="StrongPass123!")
        self.assertTrue(self.client.login(username=user.email, password="StrongPass123!"))
        self.assertEqual(self.client.get(reverse("accounts:profile")).status_code, 200)
        self.client.logout()
        response = self.client.get(reverse("accounts:profile"))
        self.assertRedirects(response, f"{reverse('accounts:login')}?next={reverse('accounts:profile')}")

    def test_password_reset_uses_console_flow(self):
        User.objects.create_user(email="reset@example.com", username="reset@example.com", password="StrongPass123!")
        response = self.client.post(reverse("accounts:password-reset"), {"email": "reset@example.com"})
        self.assertRedirects(response, reverse("accounts:password-reset-done"))
