from io import BytesIO

import qrcode
from django.contrib import messages
from django.http import HttpResponse
from django.shortcuts import get_object_or_404, redirect
from django.utils import timezone
from django.views.generic import TemplateView, View

from apps.accounts.mixins import MemberRequiredMixin, StaffRequiredMixin
from apps.accounts.models import User
from apps.memberships.models import Subscription

from .models import CheckIn, MemberQR


class MemberQRView(MemberRequiredMixin, TemplateView):
    template_name = "attendance/member.html"

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        qr, _ = MemberQR.objects.get_or_create(user=self.request.user)
        context["member_qr"] = qr
        context["checkins"] = CheckIn.objects.filter(user=self.request.user)[:12]
        context["subscription"] = Subscription.objects.filter(user=self.request.user).select_related("plan").order_by("-end_date").first()
        return context


class QRImageView(MemberRequiredMixin, View):
    def get(self, request):
        qr, _ = MemberQR.objects.get_or_create(user=request.user)
        image = qrcode.make(str(qr.token))
        output = BytesIO()
        image.save(output, format="PNG")
        return HttpResponse(output.getvalue(), content_type="image/png")


class ScannerView(StaffRequiredMixin, TemplateView):
    template_name = "attendance/scanner.html"

    def post(self, request, *args, **kwargs):
        token = request.POST.get("token", "").strip()
        member_qr = MemberQR.objects.select_related("user").filter(token=token).first()
        if not member_qr:
            context = self.get_context_data(error="That QR code is not recognized.")
            return self.render_to_response(context, status=400)
        checkin = CheckIn.objects.create(user=member_qr.user, method=CheckIn.Method.QR, checked_by=request.user)
        subscription = Subscription.objects.filter(user=member_qr.user).select_related("plan").order_by("-end_date").first()
        messages.success(request, f"{member_qr.user.get_full_name() or member_qr.user.email} checked in.")
        context = self.get_context_data(member=member_qr.user, checkin=checkin, subscription=subscription)
        return self.render_to_response(context)
