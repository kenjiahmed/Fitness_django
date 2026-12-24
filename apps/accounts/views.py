from datetime import timedelta

from django.contrib import messages
from django.contrib.auth import views as auth_views
from django.contrib.auth.mixins import LoginRequiredMixin
from django.http import HttpResponseRedirect
from django.urls import reverse_lazy
from django.utils import timezone
from django.views.generic import CreateView, TemplateView

from .forms import ProfileForm, PulseLoginForm, RegisterForm, UserDetailsForm
from apps.attendance.models import CheckIn
from apps.memberships.models import Subscription
from apps.workouts.models import WorkoutSession


class LoginView(auth_views.LoginView):
    template_name = "accounts/login.html"
    authentication_form = PulseLoginForm
    redirect_authenticated_user = True


class RegisterView(CreateView):
    form_class = RegisterForm
    template_name = "accounts/register.html"
    success_url = reverse_lazy("accounts:login")

    def form_valid(self, form):
        messages.success(self.request, "Your PulseGym account is ready. Welcome in.")
        return super().form_valid(form)


class ProfileView(LoginRequiredMixin, TemplateView):
    template_name = "accounts/profile.html"
    success_url = reverse_lazy("accounts:profile")

    def get_forms(self, data=None, files=None):
        return (
            UserDetailsForm(data=data, files=files, instance=self.request.user, prefix="user"),
            ProfileForm(data=data, instance=self.request.user.profile, prefix="profile"),
        )

    def get_streak(self):
        dates = set(CheckIn.objects.filter(user=self.request.user).values_list("timestamp__date", flat=True))
        streak = 0
        current = timezone.localdate()
        while current in dates:
            streak += 1
            current -= timedelta(days=1)
        return streak

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context.setdefault("user_form", self.get_forms()[0])
        context.setdefault("profile_form", self.get_forms()[1])
        profile = self.request.user.profile
        height_m = float(profile.height_cm) / 100 if profile.height_cm else 0
        context.update({
            "checkin_count": CheckIn.objects.filter(user=self.request.user).count(),
            "streak": self.get_streak(),
            "workout_count": WorkoutSession.objects.filter(user=self.request.user, finished_at__isnull=False).count(),
            "subscription": Subscription.objects.filter(user=self.request.user).select_related("plan").order_by("-end_date").first(),
            "bmi": round(float(profile.weight_kg) / (height_m * height_m), 1) if profile.weight_kg and height_m else None,
        })
        return context

    def post(self, request, *args, **kwargs):
        user_form, profile_form = self.get_forms(data=request.POST, files=request.FILES)
        if user_form.is_valid() and profile_form.is_valid():
            user_form.save()
            profile_form.save()
            messages.success(request, "Profile updated.")
            return HttpResponseRedirect(self.success_url)
        return self.render_to_response(self.get_context_data(user_form=user_form, profile_form=profile_form))


class PasswordResetView(auth_views.PasswordResetView):
    template_name = "accounts/password_reset.html"
    email_template_name = "accounts/password_reset_email.txt"
    success_url = reverse_lazy("accounts:password-reset-done")


class PasswordResetDoneView(auth_views.PasswordResetDoneView):
    template_name = "accounts/password_reset_done.html"


class PasswordResetConfirmView(auth_views.PasswordResetConfirmView):
    template_name = "accounts/password_reset_confirm.html"
    success_url = reverse_lazy("accounts:password-reset-complete")


class PasswordResetCompleteView(auth_views.PasswordResetCompleteView):
    template_name = "accounts/password_reset_complete.html"
