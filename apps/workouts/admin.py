from django.contrib import admin

from .models import Exercise, SetLog, WorkoutDay, WorkoutItem, WorkoutPlan, WorkoutSession


@admin.register(Exercise)
class ExerciseAdmin(admin.ModelAdmin):
    list_display = ("name", "muscle_group", "equipment", "difficulty")
    list_filter = ("muscle_group", "difficulty")
    search_fields = ("name", "muscle_group", "equipment")


class WorkoutItemInline(admin.TabularInline):
    model = WorkoutItem
    extra = 1


class WorkoutDayInline(admin.TabularInline):
    model = WorkoutDay
    extra = 1


@admin.register(WorkoutPlan)
class WorkoutPlanAdmin(admin.ModelAdmin):
    list_display = ("title", "member", "trainer", "weeks", "is_template")
    list_filter = ("is_template", "goal")
    search_fields = ("title", "member__email")
    inlines = (WorkoutDayInline,)


@admin.register(WorkoutDay)
class WorkoutDayAdmin(admin.ModelAdmin):
    list_display = ("title", "plan", "order")
    inlines = (WorkoutItemInline,)


@admin.register(WorkoutSession)
class WorkoutSessionAdmin(admin.ModelAdmin):
    list_display = ("user", "day", "started_at", "finished_at")
    list_filter = ("finished_at",)


@admin.register(SetLog)
class SetLogAdmin(admin.ModelAdmin):
    list_display = ("session", "exercise", "set_number", "weight_kg", "reps", "completed")
