from django.contrib import admin

from .models import CheckIn, MemberQR


@admin.register(MemberQR)
class MemberQRAdmin(admin.ModelAdmin):
    list_display = ("user", "token", "regenerated_at")
    search_fields = ("user__email", "token")


@admin.register(CheckIn)
class CheckInAdmin(admin.ModelAdmin):
    list_display = ("user", "timestamp", "method", "checked_by")
    list_filter = ("method", "timestamp")
    search_fields = ("user__email", "checked_by__email")
