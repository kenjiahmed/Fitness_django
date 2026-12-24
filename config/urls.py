from django.contrib import admin
from django.conf.urls.i18n import i18n_patterns
from django.urls import include, path
from django.views.i18n import set_language

from apps.core.error_views import error_404, error_500

urlpatterns = [
    path("i18n/setlang/", set_language, name="set_language"),
    path("admin/", admin.site.urls),
    path("accounts/", include("apps.accounts.urls")),
    path("dashboard/", include("apps.dashboard.urls")),
    path("memberships/", include("apps.memberships.urls")),
    path("workouts/", include("apps.workouts.urls")),
    path("classes/", include("apps.classes.urls")),
    path("progress/", include("apps.progress.urls")),
    path("attendance/", include("apps.attendance.urls")),
    path("", include("apps.core.urls")),
]

handler404 = "apps.core.error_views.error_404"
handler500 = "apps.core.error_views.error_500"
