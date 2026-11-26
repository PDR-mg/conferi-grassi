"""Controle de acesso por perfil, verificado no servidor em cada view."""
from functools import wraps

from django.contrib.auth.decorators import login_required
from django.core.exceptions import PermissionDenied


def perfil_requerido(*perfis):
    """Exige login e um dos perfis informados. Fora disso, responde 403."""

    def decorador(view):
        @login_required
        @wraps(view)
        def protegida(request, *args, **kwargs):
            if request.user.perfil not in perfis:
                raise PermissionDenied("Seu perfil não tem acesso a esta página.")
            return view(request, *args, **kwargs)

        return protegida

    return decorador


somente_gestor = perfil_requerido("gestor")
qualquer_perfil = perfil_requerido("operador", "gestor")
