from django.urls import path

from .views import GoalCreateView, MetricCreateView, ProgressView

app_name = "progress"

urlpatterns = [
    path("", ProgressView.as_view(), name="overview"),
    path("metrics/add/", MetricCreateView.as_view(), name="metric-add"),
    path("goals/add/", GoalCreateView.as_view(), name="goal-add"),
]
