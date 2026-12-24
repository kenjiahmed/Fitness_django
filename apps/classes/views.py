from datetime import datetime, time, timedelta

from django.contrib import messages
from django.db.models import Count, Q
from django.shortcuts import get_object_or_404, redirect
from django.utils import timezone
from django.views.generic import ListView, View

from apps.accounts.mixins import MemberRequiredMixin

from .models import Booking, GymClass
from .services import book_class, cancel_booking


class ClassListView(MemberRequiredMixin, ListView):
    template_name = "classes/list.html"
    context_object_name = "gym_classes"

    def get_queryset(self):
        today = timezone.localdate()
        selected = self.request.GET.get("date")
        try:
            selected_date = datetime.strptime(selected, "%Y-%m-%d").date() if selected else today
        except ValueError:
            selected_date = today
        category = self.request.GET.get("category", "")
        queryset = GymClass.objects.filter(start_time__date=selected_date, start_time__gte=timezone.now()).select_related("trainer").annotate(booked_total=Count("bookings", filter=Q(bookings__status=Booking.Status.BOOKED)))
        if category:
            queryset = queryset.filter(category=category)
        bookings = {booking.gym_class_id: booking for booking in Booking.objects.filter(user=self.request.user, gym_class__in=queryset)}
        classes = list(queryset)
        for gym_class in classes:
            gym_class.user_booking = bookings.get(gym_class.pk)
        return classes

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        selected_date = self.request.GET.get("date")
        try:
            selected_date = datetime.strptime(selected_date, "%Y-%m-%d").date() if selected_date else timezone.localdate()
        except ValueError:
            selected_date = timezone.localdate()
        context["selected_date"] = selected_date
        context["week_days"] = [selected_date + timedelta(days=offset) for offset in range(7)]
        context["categories"] = GymClass.objects.values_list("category", flat=True).distinct().order_by("category")
        return context


class BookingActionView(MemberRequiredMixin, View):
    def post(self, request, pk, action):
        gym_class = get_object_or_404(GymClass, pk=pk)
        if action == "cancel":
            booking = cancel_booking(request.user, gym_class)
            if booking:
                messages.success(request, "Your booking was cancelled.")
        else:
            booking = book_class(request.user, gym_class)
            if booking.status == Booking.Status.WAITLIST:
                messages.info(request, "This class is full. You are on the waitlist.")
            else:
                messages.success(request, "You are booked in.")
        return redirect(request.META.get("HTTP_REFERER") or "classes:list")
