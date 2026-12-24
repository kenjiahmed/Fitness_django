from django.contrib.auth.decorators import login_required
from django.shortcuts import get_object_or_404, redirect, render

from .models import Payment, Plan, Subscription


def plan_list(request):
    plans = Plan.objects.filter(is_active=True)
    current = None
    if request.user.is_authenticated:
        current = Subscription.objects.filter(user=request.user, status=Subscription.Status.ACTIVE).select_related("plan").first()
    return render(request, "memberships/plans.html", {"plans": plans, "current": current})


@login_required

def choose_plan(request, slug):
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
