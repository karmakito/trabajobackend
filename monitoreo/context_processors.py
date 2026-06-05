"""Expone el rol del usuario actual a todas las plantillas como `rol_actual`."""
from .permisos import rol_de


def rol_usuario(request):
    return {'rol_actual': rol_de(request.user)}
