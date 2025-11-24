"""
Signals for the Users app.

Handles:
- Automatic Profile creation
- Automatic Profile saving
- Role assignment rules
- Optional welcome notifications
- Logging of account creation events
"""
from django.db.models.signals import post_save
from django.dispatch import receiver
from django.contrib.auth.models import User
from .models import PersonalProfile, AccountSettings, Role

@receiver(post_save, sender=User)
def create_user_profiles(sender, instance, created, **kwargs):
    if created:
        # Crear perfil personal
        PersonalProfile.objects.create(user=instance)

        # Crear configuración de cuenta
        settings = AccountSettings.objects.create(user=instance)

        # Asignar rol por defecto "student"
        default_role, _ = Role.objects.get_or_create(name='student')
        settings.roles.add(default_role)
