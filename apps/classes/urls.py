from django.urls import path

from .views import BookingActionView, ClassListView

app_name = "classes"

urlpatterns = [
    path("", ClassListView.as_view(), name="list"),
    path("<int:pk>/book/", BookingActionView.as_view(), {"action": "book"}, name="book"),
    path("<int:pk>/waitlist/", BookingActionView.as_view(), {"action": "book"}, name="waitlist"),
    path("<int:pk>/cancel/", BookingActionView.as_view(), {"action": "cancel"}, name="cancel"),
]
