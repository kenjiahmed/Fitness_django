from django.db.models.signals import post_save
from django.dispatch import receiver

from apps.accounts.models import User

from .models import MemberQR


@receiver(post_save, sender=User)
def create_member_qr(sender, instance, created, **kwargs):
    if created:
        MemberQR.objects.get_or_create(user=instance)
