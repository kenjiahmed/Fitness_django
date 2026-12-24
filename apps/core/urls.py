from django.urls import path

from .views import home, manifest, offline, service_worker, ui_showcase

app_name = "core"

urlpatterns = [
    path("", home, name="home"),
    path("ui/", ui_showcase, name="ui-showcase"),
    path("offline/", offline, name="offline"),
    path("sw.js", service_worker, name="service-worker"),
    path("manifest.json", manifest, name="manifest"),
]
