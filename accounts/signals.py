from django.contrib.auth import get_user_model
from django.db.models.signals import post_save
from django.dispatch import receiver
from .models import Profile

User = get_user_model()


@receiver(post_save, sender=User)
def create_or_sync_user_profile(sender, instance, created, **kwargs):
    """Otomatis membuat atau menyinkronkan Profile setiap kali User disimpan."""
    default_role = Profile.ROLE_ADMIN if instance.is_superuser else Profile.ROLE_PARTICIPANT
    profile, profile_created = Profile.objects.get_or_create(
        user=instance,
        defaults={'role': default_role},
    )
    if not profile_created and instance.is_superuser and profile.role != Profile.ROLE_ADMIN:
        profile.role = Profile.ROLE_ADMIN
        profile.save(update_fields=['role', 'updated_at'])
