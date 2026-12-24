from django.contrib import messages
from django.db.models import Q
from django.shortcuts import get_object_or_404, redirect, render
from django.utils import timezone
from django.views.generic import DetailView, ListView, TemplateView

from apps.accounts.mixins import MemberRequiredMixin

from .models import Exercise, SetLog, WorkoutDay, WorkoutPlan, WorkoutSession


class PlanListView(MemberRequiredMixin, ListView):
    template_name = "workouts/plans.html"
    context_object_name = "plans"

    def get_queryset(self):
        return WorkoutPlan.objects.filter(Q(member=self.request.user) | Q(is_template=True)).prefetch_related("days")


class PlanDetailView(MemberRequiredMixin, DetailView):
    template_name = "workouts/plan_detail.html"
    context_object_name = "plan"

    def get_queryset(self):
        return WorkoutPlan.objects.filter(Q(member=self.request.user) | Q(is_template=True)).prefetch_related("days__items__exercise")

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context["selected_day"] = self.object.days.first()
        return context


class ExerciseLibraryView(MemberRequiredMixin, ListView):
    template_name = "workouts/library.html"
    context_object_name = "exercises"
    paginate_by = 18

    def get_queryset(self):
        queryset = Exercise.objects.all()
        query = self.request.GET.get("q", "").strip()
        muscle_group = self.request.GET.get("muscle_group", "").strip()
        if query:
            queryset = queryset.filter(Q(name__icontains=query) | Q(muscle_group__icontains=query) | Q(equipment__icontains=query))
        if muscle_group:
            queryset = queryset.filter(muscle_group__iexact=muscle_group)
        return queryset

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context["muscle_groups"] = Exercise.objects.values_list("muscle_group", flat=True).distinct().order_by("muscle_group")
        context["query"] = self.request.GET.get("q", "")
        return context


def start_workout(request, pk):
    if request.method != "POST":
        return redirect("workouts:plan-detail", pk=pk)
    plan = get_object_or_404(WorkoutPlan.objects.filter(Q(member=request.user) | Q(is_template=True)), pk=pk)
    day = get_object_or_404(WorkoutDay, plan=plan)
    session = WorkoutSession.objects.create(user=request.user, day=day)
    return redirect("workouts:live", pk=session.pk)


class LiveWorkoutView(MemberRequiredMixin, TemplateView):
    template_name = "workouts/live.html"

    def get_session(self):
        return get_object_or_404(WorkoutSession.objects.select_related("day__plan").prefetch_related("day__items__exercise", "set_logs"), pk=self.kwargs["pk"], user=self.request.user)

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        session = self.get_session()
        context.update({"session": session, "items": session.day.items.all(), "finished": session.finished_at is not None})
        return context

    def post(self, request, *args, **kwargs):
        session = self.get_session()
        if request.POST.get("action") == "finish":
            session.finished_at = timezone.now()
            session.save(update_fields=("finished_at",))
            messages.success(request, "Workout complete. Strong work.")
        elif not session.finished_at:
            exercise_id = request.POST.get("exercise_id")
            set_number = request.POST.get("set_number")
            if exercise_id and set_number:
                SetLog.objects.update_or_create(
                    session=session,
                    exercise_id=exercise_id,
                    set_number=set_number,
                    defaults={"weight_kg": request.POST.get("weight_kg") or None, "reps": request.POST.get("reps") or 0, "completed": True},
                )
        return redirect("workouts:live", pk=session.pk)
