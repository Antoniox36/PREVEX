from functools import wraps

from flask import abort

from flask_login import (
    current_user,
    login_required
)


def roles_requeridos(*roles):
    """Restringe una ruta a determinados roles."""

    roles_permitidos = {
        rol.strip().casefold()
        for rol in roles
    }

    def decorador(funcion):

        @wraps(funcion)
        @login_required
        def verificar_permisos(*args, **kwargs):

            if not current_user.is_active:
                abort(403)

            if not current_user.rol:
                abort(403)

            rol_actual = (
                current_user.rol.nombre
                .strip()
                .casefold()
            )

            if rol_actual not in roles_permitidos:
                abort(403)

            return funcion(*args, **kwargs)

        return verificar_permisos

    return decorador


def administrador_requerido(funcion):
    """Permite únicamente usuarios administradores."""

    return roles_requeridos(
        "Administrador"
    )(funcion)