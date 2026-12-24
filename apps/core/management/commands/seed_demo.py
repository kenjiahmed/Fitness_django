from datetime import date, datetime, time, timedelta
from decimal import Decimal

from django.core.management.base import BaseCommand
from django.db import transaction
from django.utils import timezone

from apps.accounts.models import User
from apps.attendance.models import CheckIn
from apps.classes.models import Booking, GymClass
from apps.memberships.models import Payment, Plan, Subscription
from apps.progress.models import BodyMetric, Goal
from apps.workouts.models import Exercise, WorkoutDay, WorkoutItem, WorkoutPlan


class Command(BaseCommand):
    help = "Create or update the PulseGym demo dataset."

    @transaction.atomic
    def handle(self, *args, **options):
        admin = self.user("admin@pulsegym.com", "Demo Admin", User.Role.ADMIN, staff=True)
        trainer_one = self.user("trainer@pulsegym.com", "Alex Rivera", User.Role.TRAINER)
        trainer_two = self.user("trainer2@pulsegym.com", "Jordan Lee", User.Role.TRAINER)
        member_emails = ["member@pulsegym.com"] + [f"member{index}@pulsegym.com" for index in range(2, 11)]
        members = [self.user(email, f"Member {index}", User.Role.MEMBER) for index, email in enumerate(member_emails, start=1)]

        plans = self.create_plans()
        exercises = self.create_exercises()
        self.create_subscriptions(members, plans)
        self.create_workout_templates(trainer_one, exercises)
        self.create_classes(trainer_one, trainer_two)
        self.create_progress(members)
        self.create_checkins(members, admin)

        self.stdout.write(self.style.SUCCESS("PulseGym demo data is ready."))
        self.stdout.write("Accounts: admin@pulsegym.com, trainer@pulsegym.com, member@pulsegym.com")
        self.stdout.write("Password: Demo1234!")
        self.stdout.write(f"Created or updated {len(plans)} plans, {len(exercises)} exercises, and {len(members)} members.")

    def user(self, email, full_name, role, staff=False):
        first_name, _, last_name = full_name.partition(" ")
        user, created = User.objects.get_or_create(email=email, defaults={"username": email, "role": role, "first_name": first_name, "last_name": last_name})
        changed = False
        if user.role != role:
            user.role = role
            changed = True
        if staff and (not user.is_staff or not user.is_superuser):
            user.is_staff = True
            user.is_superuser = True
            changed = True
        if created or not user.check_password("Demo1234!"):
            user.set_password("Demo1234!")
            changed = True
        if changed:
            user.save()
        return user

    def create_plans(self):
        data = [
            ("Essential", "essential", Decimal("29.00"), 30, "A focused start for a consistent routine.", ["Open gym access", "Intro assessment", "Progress tracking"], False),
            ("Momentum", "momentum", Decimal("59.00"), 30, "More support for more ambitious goals.", ["Unlimited gym access", "Small group classes", "Monthly coach check-in", "Progress tracking"], True),
            ("Peak", "peak", Decimal("99.00"), 30, "A complete coaching experience.", ["Unlimited gym access", "Unlimited classes", "Weekly personal training", "Nutrition review"], False),
        ]
        plans = []
        for name, slug, price, duration, description, features, featured in data:
            plan, _ = Plan.objects.update_or_create(slug=slug, defaults={"name": name, "price": price, "duration_days": duration, "description": description, "features": features, "is_active": True, "is_featured": featured})
            plans.append(plan)
        return plans

    def create_exercises(self):
        names = [
            "Goblet squat", "Barbell back squat", "Romanian deadlift", "Walking lunge", "Leg press", "Hip thrust", "Calf raise", "Step-up", "Bulgarian split squat", "Kettlebell swing",
            "Bench press", "Incline dumbbell press", "Push-up", "Cable fly", "Dumbbell pullover", "Chest press", "Close-grip press", "Floor press", "Landmine press", "Pec deck",
            "Lat pulldown", "Single-arm row", "Seated cable row", "Pull-up", "Chest-supported row", "Face pull", "Straight-arm pulldown", "Dumbbell row", "Reverse fly", "Back extension",
            "Overhead press", "Lateral raise", "Front raise", "Arnold press", "Dumbbell curl", "Hammer curl", "Tricep pushdown", "Skull crusher", "Dead bug", "Plank",
        ]
        groups = ["Legs"] * 10 + ["Chest"] * 10 + ["Back"] * 10 + ["Shoulders"] * 10
        exercises = []
        for name, group in zip(names, groups):
            exercise, _ = Exercise.objects.get_or_create(name=name, defaults={"muscle_group": group, "equipment": "Dumbbells", "difficulty": Exercise.Difficulty.BEGINNER, "instructions": f"Perform {name.lower()} with controlled form and steady breathing."})
            exercises.append(exercise)
        return exercises

    def create_subscriptions(self, members, plans):
        for index, member in enumerate(members):
            plan = plans[index % len(plans)]
            subscription, _ = Subscription.objects.get_or_create(user=member, plan=plan, status=Subscription.Status.ACTIVE, defaults={"start_date": timezone.localdate() - timedelta(days=7), "end_date": timezone.localdate() + timedelta(days=23)})
            Payment.objects.get_or_create(subscription=subscription, reference=f"DEMO-{member.pk:04d}", defaults={"amount": plan.price, "method": Payment.Method.CARD_MOCK})

    def create_workout_templates(self, trainer, exercises):
        for title, goal, selected in (("Foundation strength", "Build muscle", exercises[:4]), ("Athletic momentum", "Endurance", exercises[10:14])):
            plan, _ = WorkoutPlan.objects.get_or_create(title=title, trainer=trainer, is_template=True, defaults={"description": "A demo template for steady progress.", "goal": goal, "weeks": 4})
            day, _ = WorkoutDay.objects.get_or_create(plan=plan, order=0, defaults={"weekday": 1, "title": "Full body focus"})
            for order, exercise in enumerate(selected):
                WorkoutItem.objects.get_or_create(day=day, exercise=exercise, defaults={"sets": 3, "reps": "8-12", "rest_seconds": 90, "order": order})

    def create_classes(self, trainer_one, trainer_two):
        now = timezone.localtime()
        for offset in range(14):
            class_date = now.date() + timedelta(days=offset)
            for index, (title, category, trainer) in enumerate((("Strength Lab", "Strength", trainer_one), ("Flow & Mobility", "Mobility", trainer_two))):
                start = timezone.make_aware(datetime.combine(class_date, time(7 + index * 5, 30)))
                gym_class, _ = GymClass.objects.get_or_create(title=title, start_time=start, defaults={"description": "A demo PulseGym group session.", "trainer": trainer, "capacity": 12, "duration_min": 45, "room": "Studio A", "category": category, "is_recurring": True})
                if offset < 3:
                    member = User.objects.filter(role=User.Role.MEMBER).order_by("id")[offset]
                    Booking.objects.get_or_create(user=member, gym_class=gym_class, defaults={"status": Booking.Status.BOOKED})

    def create_progress(self, members):
        for index, member in enumerate(members):
            metric_date = timezone.localdate() - timedelta(days=7)
            BodyMetric.objects.update_or_create(user=member, date=metric_date, defaults={"weight_kg": Decimal("70.0") + index, "body_fat_pct": Decimal("18.0") + Decimal(index) / 2, "waist_cm": Decimal("80.0") + index})
            Goal.objects.get_or_create(user=member, type=Goal.Type.WEIGHT, defaults={"target_value": Decimal("68.0"), "target_date": timezone.localdate() + timedelta(days=60)})

    def create_checkins(self, members, admin):
        for index, member in enumerate(members):
            checkin_time = timezone.make_aware(datetime.combine(timezone.localdate() - timedelta(days=index), time(8, 0)))
            CheckIn.objects.get_or_create(user=member, timestamp=checkin_time, defaults={"method": CheckIn.Method.QR, "checked_by": admin})
