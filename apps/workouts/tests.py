from django.test import TestCase
from django.urls import reverse

from apps.accounts.models import User

from .models import Exercise, SetLog, WorkoutDay, WorkoutItem, WorkoutPlan, WorkoutSession


class WorkoutFlowTests(TestCase):
    def setUp(self):
        self.user = User.objects.create_user(email="workout@example.com", username="workout@example.com", password="StrongPass123!")
        self.other_user = User.objects.create_user(email="other@example.com", username="other@example.com", password="StrongPass123!")
        exercise = Exercise.objects.create(name="Goblet squat", muscle_group="Legs", equipment="Dumbbell", instructions="Sit low and drive through the floor.")
        self.plan = WorkoutPlan.objects.create(title="Foundation", member=self.user, description="Build a base.")
        self.day = WorkoutDay.objects.create(plan=self.plan, title="Lower body", order=0)
        WorkoutItem.objects.create(day=self.day, exercise=exercise, sets=2, reps="8-10", order=0)
        self.exercise = exercise

    def test_member_can_start_and_log_live_session(self):
        self.client.force_login(self.user)
        response = self.client.post(reverse("workouts:start-workout", args=[self.plan.pk]))
        session = WorkoutSession.objects.get(user=self.user)
        self.assertRedirects(response, reverse("workouts:live", args=[session.pk]))
        response = self.client.post(reverse("workouts:live", args=[session.pk]), {"exercise_id": self.exercise.pk, "set_number": 1, "weight_kg": "20", "reps": 10})
        self.assertRedirects(response, reverse("workouts:live", args=[session.pk]))
        self.assertTrue(SetLog.objects.get(session=session).completed)
        self.client.post(reverse("workouts:live", args=[session.pk]), {"action": "finish"})
        self.assertIsNotNone(WorkoutSession.objects.get(pk=session.pk).finished_at)

    def test_member_cannot_see_another_members_plan(self):
        self.client.force_login(self.other_user)
        response = self.client.get(reverse("workouts:plan-detail", args=[self.plan.pk]))
        self.assertEqual(response.status_code, 404)
