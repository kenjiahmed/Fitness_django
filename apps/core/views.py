from django.http import FileResponse
from django.shortcuts import render
from django.conf import settings


def ui_showcase(request):
    return render(request, "core/ui_showcase.html")


def home(request):
    return render(request, "core/home.html")


def offline(request):
    return render(request, "offline.html")


def service_worker(request):
    return FileResponse(open(settings.BASE_DIR / "static" / "sw.js", "rb"), content_type="application/javascript")


def manifest(request):
    return FileResponse(open(settings.BASE_DIR / "static" / "manifest.json", "rb"), content_type="application/manifest+json")
