from django.contrib.auth.views import LogoutView, PasswordChangeDoneView, PasswordChangeView
from django.urls import path

from .views import (LoginView, PasswordResetCompleteView, PasswordResetConfirmView,
                    PasswordResetDoneView, PasswordResetView, ProfileView,
                    RegisterView)

app_name = "accounts"

urlpatterns = [
    path("login/", LoginView.as_view(), name="login"),
    path("logout/", LogoutView.as_view(), name="logout"),
    path("register/", RegisterView.as_view(), name="register"),
    path("profile/", ProfileView.as_view(), name="profile"),
    path("password-change/", PasswordChangeView.as_view(template_name="accounts/password_change.html", success_url="/accounts/password-change/done/"), name="password-change"),
    path("password-change/done/", PasswordChangeDoneView.as_view(template_name="accounts/password_change_done.html"), name="password-change-done"),
    path("password-reset/", PasswordResetView.as_view(), name="password-reset"),
    path("password-reset/done/", PasswordResetDoneView.as_view(), name="password-reset-done"),
    path("password-reset/<uidb64>/<token>/", PasswordResetConfirmView.as_view(), name="password-reset-confirm"),
    path("password-reset/complete/", PasswordResetCompleteView.as_view(), name="password-reset-complete"),
]
