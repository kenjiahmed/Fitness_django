import json

from django.contrib import messages
from django.urls import reverse_lazy
from django.views.generic import CreateView, TemplateView

from apps.accounts.mixins import MemberRequiredMixin

from .forms import BodyMetricForm, GoalForm
from .models import BodyMetric, Goal


class ProgressView(MemberRequiredMixin, TemplateView):
    template_name = "progress/overview.html"

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        metrics = list(BodyMetric.objects.filter(user=self.request.user).order_by("date"))
        goals = Goal.objects.filter(user=self.request.user)
        context.update({
            "metrics": metrics,
            "goals": goals,
            "latest_metric": metrics[-1] if metrics else None,
            "chart_data": json.dumps({
                "labels": [metric.date.strftime("%b %d") for metric in metrics],
                "weight": [float(metric.weight_kg) if metric.weight_kg is not None else None for metric in metrics],
                "body_fat": [float(metric.body_fat_pct) if metric.body_fat_pct is not None else None for metric in metrics],
            }),
        })
        return context


class MetricCreateView(MemberRequiredMixin, CreateView):
    form_class = BodyMetricForm
    template_name = "progress/form.html"
    success_url = reverse_lazy("progress:overview")
    page_title = "Log a metric"
    eyebrow = "PROGRESS / NEW CHECK-IN"

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context["page_title"] = self.page_title
        context["eyebrow"] = self.eyebrow
        return context

    def form_valid(self, form):
        form.instance.user = self.request.user
        messages.success(self.request, "Progress check-in saved.")
        return super().form_valid(form)


class GoalCreateView(MemberRequiredMixin, CreateView):
    form_class = GoalForm
    template_name = "progress/form.html"
    success_url = reverse_lazy("progress:overview")
    page_title = "Set a goal"
    eyebrow = "PROGRESS / NEW GOAL"

    def form_valid(self, form):
        form.instance.user = self.request.user
        messages.success(self.request, "Goal added to your progress.")
        return super().form_valid(form)

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context["page_title"] = self.page_title
        context["eyebrow"] = self.eyebrow
        return context
