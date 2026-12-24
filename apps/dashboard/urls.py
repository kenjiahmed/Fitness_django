from django.urls import path

from .views import MemberDashboardView, ReportCsvView, StaffDashboardView, TrainerWorkspaceView

app_name = "dashboard"

urlpatterns = [
    path("", MemberDashboardView.as_view(), name="member"),
    path("staff/", StaffDashboardView.as_view(), name="staff"),
    path("trainer/", TrainerWorkspaceView.as_view(), name="trainer"),
    path("reports.csv", ReportCsvView.as_view(), name="report-csv"),
]
