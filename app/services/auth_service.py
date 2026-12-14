from datetime import datetime, timezone

from werkzeug.security import (
    generate_password_hash,
    check_password_hash
)

from app.extensions import db
from app.models import Usuario


# Se utiliza cuando el usuario consultado no existe.
# Mantiene una operación de verificación equivalente.

HASH_REFERENCIA = generate_password_hash(
    "prevex-verificacion-interna"
)


class AuthService:
    """Servicios de autenticación de PREVEX."""

    @staticmethod
    def autenticar(username, password):

        if not username or not password:
            return None

        username = username.strip()

        usuario = db.session.scalar(
            db.select(Usuario).where(
                Usuario.username == username
            )
        )

        # Usuario inexistente

        if usuario is None:

            check_password_hash(
                HASH_REFERENCIA,
                password
            )

            return None

        # Contraseña incorrecta

        if not usuario.verificar_password(password):
            return None

        # Cuenta, rol o empleado inactivo

        if not usuario.is_active:
            return None

        return usuario

    @staticmethod
    def registrar_acceso(usuario):

        try:

            # Almacenamiento en UTC
            usuario.ultimo_acceso = (
                datetime.now(timezone.utc)
                .replace(tzinfo=None)
            )

            db.session.commit()

        except Exception:

            db.session.rollback()
            raise