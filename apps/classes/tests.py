from datetime import timedelta

from django.test import TestCase
from django.urls import reverse
from django.utils import timezone

from apps.accounts.models import User

from .models import Booking, GymClass
from .services import book_class, cancel_booking


class ClassBookingTests(TestCase):
    def setUp(self):
        self.first = User.objects.create_user(email="first@class.test", username="first@class.test", password="StrongPass123!")
        self.second = User.objects.create_user(email="second@class.test", username="second@class.test", password="StrongPass123!")
        self.third = User.objects.create_user(email="third@class.test", username="third@class.test", password="StrongPass123!")
        self.gym_class = GymClass.objects.create(title="Strength Lab", capacity=1, start_time=timezone.now() + timedelta(days=1), category="Strength")

    def test_capacity_creates_waitlist_and_cancel_promotes(self):
        first_booking = book_class(self.first, self.gym_class)
        second_booking = book_class(self.second, self.gym_class)
        self.assertEqual(first_booking.status, Booking.Status.BOOKED)
        self.assertEqual(second_booking.status, Booking.Status.WAITLIST)
        cancel_booking(self.first, self.gym_class)
        self.assertEqual(Booking.objects.get(user=self.second, gym_class=self.gym_class).status, Booking.Status.BOOKED)

    def test_member_can_book_through_view(self):
        self.client.force_login(self.third)
        response = self.client.post(reverse("classes:book", args=[self.gym_class.pk]))
        self.assertRedirects(response, reverse("classes:list"))
        self.assertTrue(Booking.objects.filter(user=self.third, gym_class=self.gym_class).exists())
