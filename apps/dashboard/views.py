import csv
from datetime import timedelta

from django.db.models import Count, Q, Sum
from django.http import HttpResponse
from django.shortcuts import get_object_or_404, redirect, render
from django.utils import timezone
from django.views.generic import TemplateView

from apps.accounts.mixins import MemberRequiredMixin, StaffRequiredMixin, TrainerRequiredMixin
from apps.accounts.models import User
from apps.attendance.models import CheckIn
from apps.classes.models import GymClass
from apps.memberships.models import Payment, Plan, Subscription
from apps.workouts.models import WorkoutPlan


class MemberDashboardView(MemberRequiredMixin, TemplateView):
    template_name = "dashboard/member.html"

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        subscription = Subscription.objects.filter(user=self.request.user).select_related("plan").order_by("-end_date").first()
        context.update({
            "subscription": subscription,
            "recent_payments": Payment.objects.filter(subscription__user=self.request.user).select_related("subscription__plan")[:3],
            "weekly_activity": [42, 68, 51, 82, 61, 34, 20],
        })
        return context


class StaffDashboardView(StaffRequiredMixin, TemplateView):
    template_name = "dashboard/staff.html"

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        today = timezone.localdate()
        month_start = today.replace(day=1)
        context.update({
            "active_members": Subscription.objects.filter(status=Subscription.Status.ACTIVE, end_date__gte=today).values("user_id").distinct().count(),
            "revenue": Payment.objects.filter(paid_at__date__gte=month_start).aggregate(total=Sum("amount"))["total"] or 0,
            "checkins_today": CheckIn.objects.filter(timestamp__date=today).count(),
            "expiring": Subscription.objects.filter(status=Subscription.Status.ACTIVE, end_date__range=(today, today + timedelta(days=7))).select_related("user", "plan"),
            "popular_classes": GymClass.objects.filter(start_time__gte=timezone.now()).annotate(booked_total=Count("bookings", filter=Q(bookings__status="booked"))).order_by("-booked_total", "start_time")[:5],
        })
        return context


class TrainerWorkspaceView(TrainerRequiredMixin, TemplateView):
    template_name = "dashboard/trainer.html"

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context.update({
            "classes": GymClass.objects.filter(trainer=self.request.user, start_time__gte=timezone.now()).annotate(booked_total=Count("bookings", filter=Q(bookings__status="booked"))).order_by("start_time")[:8],
            "plans": WorkoutPlan.objects.filter(trainer=self.request.user).prefetch_related("days"),
            "member_count": User.objects.filter(role=User.Role.MEMBER, is_active=True).count(),
        })
        return context


class ReportCsvView(StaffRequiredMixin, TemplateView):
    def get(self, request, *args, **kwargs):
        response = HttpResponse(content_type="text/csv")
        response["Content-Disposition"] = 'attachment; filename="pulsegym-report.csv"'
        writer = csv.writer(response)
        writer.writerow(("Member", "Plan", "Subscription status", "End date", "Revenue"))
        rows = Subscription.objects.select_related("user", "plan").order_by("end_date")
        payments = Payment.objects.filter(subscription__in=rows).values("subscription_id").annotate(total=Sum("amount"))
        totals = {row["subscription_id"]: row["total"] for row in payments}
        for subscription in rows:
            writer.writerow((subscription.user.email, subscription.plan.name, subscription.status, subscription.end_date, totals.get(subscription.pk, 0)))
        return response


def plan_list(request):
    plans = Plan.objects.filter(is_active=True)
    current = None
    if request.user.is_authenticated:
        current = Subscription.objects.filter(user=request.user, status=Subscription.Status.ACTIVE).select_related("plan").first()
    return render(request, "memberships/plans.html", {"plans": plans, "current": current})


def choose_plan(request, slug):
    if not request.user.is_authenticated:
        return redirect("accounts:login")
    plan = get_object_or_404(Plan, slug=slug, is_active=True)
    if request.method == "POST":
        old = Subscription.objects.filter(user=request.user, status=Subscription.Status.ACTIVE).first()
        if old:
            old.status = Subscription.Status.CANCELLED
            old.save(update_fields=("status",))
        subscription = Subscription.for_plan(request.user, plan)
        Payment.objects.create(subscription=subscription, amount=plan.price, reference=f"PG-{subscription.pk:06d}")
        return redirect("dashboard:member")
    return render(request, "memberships/checkout.html", {"plan": plan})
