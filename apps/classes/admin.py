from django.contrib import admin

from .models import Booking, GymClass


@admin.register(GymClass)
class GymClassAdmin(admin.ModelAdmin):
    list_display = ("title", "start_time", "trainer", "category", "capacity", "is_recurring")
    list_filter = ("category", "is_recurring")
    search_fields = ("title", "room", "trainer__email")


@admin.register(Booking)
class BookingAdmin(admin.ModelAdmin):
    list_display = ("user", "gym_class", "status", "created_at")
    list_filter = ("status",)
    search_fields = ("user__email", "gym_class__title")
