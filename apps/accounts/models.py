from django.contrib.auth.models import AbstractUser
from django.db import models


class User(AbstractUser):
    class Role(models.TextChoices):
        MEMBER = "member", "Member"
        TRAINER = "trainer", "Trainer"
        ADMIN = "admin", "Admin"

    email = models.EmailField(unique=True)
    role = models.CharField(max_length=20, choices=Role.choices, default=Role.MEMBER)
    phone = models.CharField(max_length=30, blank=True)
    avatar = models.ImageField(upload_to="avatars/", blank=True)
    birth_date = models.DateField(null=True, blank=True)
    gender = models.CharField(max_length=30, blank=True)

    USERNAME_FIELD = "email"
    REQUIRED_FIELDS = ["username"]

    def __str__(self):
        return self.get_full_name() or self.email


class Profile(models.Model):
    class Goal(models.TextChoices):
        LOSE_FAT = "lose_fat", "Lose fat"
        BUILD_MUSCLE = "build_muscle", "Build muscle"
        ENDURANCE = "endurance", "Endurance"
        GENERAL = "general", "General fitness"

    class Experience(models.TextChoices):
        BEGINNER = "beginner", "Beginner"
        INTERMEDIATE = "intermediate", "Intermediate"
        ADVANCED = "advanced", "Advanced"

    class Theme(models.TextChoices):
        LIGHT = "light", "Light"
        DARK = "dark", "Dark"
        AUTO = "auto", "Auto"

    user = models.OneToOneField(User, on_delete=models.CASCADE, related_name="profile")
    height_cm = models.PositiveSmallIntegerField(null=True, blank=True)
    weight_kg = models.DecimalField(max_digits=5, decimal_places=1, null=True, blank=True)
    goal = models.CharField(max_length=20, choices=Goal.choices, default=Goal.GENERAL)
    experience = models.CharField(max_length=20, choices=Experience.choices, default=Experience.BEGINNER)
    emergency_contact = models.CharField(max_length=120, blank=True)
    bg_preference = models.CharField(max_length=20, choices=(("photo", "Photo"), ("gradient", "Gradient")), default="gradient")
    theme = models.CharField(max_length=10, choices=Theme.choices, default=Theme.AUTO)

    def __str__(self):
        return f"Profile for {self.user.email}"
