from django.db import transaction

from .models import Booking, GymClass


@transaction.atomic
def book_class(user, gym_class):
    gym_class = GymClass.objects.select_for_update().get(pk=gym_class.pk)
    existing = Booking.objects.filter(user=user, gym_class=gym_class).first()
    if existing and existing.status in (Booking.Status.BOOKED, Booking.Status.WAITLIST):
        return existing
    status = Booking.Status.BOOKED if gym_class.booked_count < gym_class.capacity else Booking.Status.WAITLIST
    if existing:
        existing.status = status
        existing.save(update_fields=("status",))
        return existing
    return Booking.objects.create(user=user, gym_class=gym_class, status=status)


@transaction.atomic
def cancel_booking(user, gym_class):
    gym_class = GymClass.objects.select_for_update().get(pk=gym_class.pk)
    booking = Booking.objects.filter(user=user, gym_class=gym_class).first()
    if not booking or booking.status == Booking.Status.CANCELLED:
        return None
    was_booked = booking.status in (Booking.Status.BOOKED, Booking.Status.ATTENDED)
    booking.status = Booking.Status.CANCELLED
    booking.save(update_fields=("status",))
    if was_booked:
        next_booking = Booking.objects.select_for_update().filter(gym_class=gym_class, status=Booking.Status.WAITLIST).order_by("created_at").first()
        if next_booking:
            next_booking.status = Booking.Status.BOOKED
            next_booking.save(update_fields=("status",))
    return booking
