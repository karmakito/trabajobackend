"""Crea automáticamente un Perfil cuando se registra un usuario."""
from django.conf import settings
from django.db.models.signals import post_save
from django.dispatch import receiver

from .models import Perfil, Rol


@receiver(post_save, sender=settings.AUTH_USER_MODEL)
def crear_perfil(sender, instance, created, **kwargs):
    if not created:
        return
    nombre_rol = 'admin' if instance.is_superuser else 'ciudadano'
    rol, _ = Rol.objects.get_or_create(nombre=nombre_rol)
    Perfil.objects.get_or_create(usuario=instance, defaults={'rol': rol})
