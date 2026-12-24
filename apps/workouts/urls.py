from django.urls import path

from .views import ExerciseLibraryView, LiveWorkoutView, PlanDetailView, PlanListView, start_workout

app_name = "workouts"

urlpatterns = [
    path("", PlanListView.as_view(), name="plans"),
    path("library/", ExerciseLibraryView.as_view(), name="library"),
    path("plans/<int:pk>/", PlanDetailView.as_view(), name="plan-detail"),
    path("plans/<int:pk>/start/", start_workout, name="start-workout"),
    path("live/<int:pk>/", LiveWorkoutView.as_view(), name="live"),
]
