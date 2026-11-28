from django.db.models.signals import post_save
from django.dispatch import receiver
from django.conf import settings
from .models import Workspace


@receiver(post_save, sender=settings.AUTH_USER_MODEL)
def create_workspace(sender, instance, created, **kwargs):
    if created:
        Workspace.objects.get_or_create(
            owner=instance,
            defaults={
                "nom": f"Espace de {instance.get_full_name() or instance.username}",
                "quota_bytes": instance.quota_bytes,
            },
        )