from django.urls import path

from .views import choose_plan, plan_list

app_name = "memberships"

urlpatterns = [
    path("plans/", plan_list, name="plans"),
    path("plans/<slug:slug>/choose/", choose_plan, name="choose-plan"),
]
