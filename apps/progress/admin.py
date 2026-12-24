from django.contrib import admin

from .models import BodyMetric, Goal


@admin.register(BodyMetric)
class BodyMetricAdmin(admin.ModelAdmin):
    list_display = ("user", "date", "weight_kg", "body_fat_pct", "waist_cm")
    list_filter = ("date",)
    search_fields = ("user__email",)


@admin.register(Goal)
class GoalAdmin(admin.ModelAdmin):
    list_display = ("user", "type", "target_value", "target_date", "achieved")
    list_filter = ("type", "achieved")
    search_fields = ("user__email",)
