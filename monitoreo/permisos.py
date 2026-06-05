"""Control de acceso basado en el rol del Perfil (admin / inspector / ciudadano)."""
from functools import wraps

from django.core.exceptions import PermissionDenied
from django.contrib.auth.views import redirect_to_login


def rol_de(user):
    """Devuelve el nombre del rol del usuario, o None si no tiene perfil/rol.

    Los superusuarios se tratan siempre como 'admin'.
    """
    if not user.is_authenticated:
        return None
    if user.is_superuser:
        return 'admin'
    perfil = getattr(user, 'perfil', None)
    if perfil and perfil.rol:
        return perfil.rol.nombre
    return None


def rol_requerido(*roles):
    """Permite la vista solo si el usuario tiene uno de los roles indicados.

    Sin autenticar -> redirige al login. Autenticado sin permiso -> 403.
    """
    def decorador(view):
        @wraps(view)
        def envoltura(request, *args, **kwargs):
            if not request.user.is_authenticated:
                return redirect_to_login(request.get_full_path())
            if rol_de(request.user) not in roles:
                raise PermissionDenied("No tienes permiso para realizar esta acción.")
            return view(request, *args, **kwargs)
        return envoltura
    return decorador
