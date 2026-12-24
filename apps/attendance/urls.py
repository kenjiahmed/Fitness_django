from django.urls import path

from .views import MemberQRView, QRImageView, ScannerView

app_name = "attendance"

urlpatterns = [
    path("", MemberQRView.as_view(), name="member"),
    path("qr.png", QRImageView.as_view(), name="qr-image"),
    path("scanner/", ScannerView.as_view(), name="scanner"),
]
