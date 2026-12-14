from flask_login import UserMixin

from werkzeug.security import (
    generate_password_hash,
    check_password_hash
)

from sqlalchemy import func

from app.extensions import db, login_manager


class Usuario(UserMixin, db.Model):

    __tablename__ = "usuarios"

    __table_args__ = (
        db.CheckConstraint(
            "length(trim(username)) >= 3",
            name="ck_usuario_username"
        ),
    )

    id = db.Column(
        db.Integer,
        primary_key=True
    )

    username = db.Column(
        db.String(50, collation="NOCASE"),
        unique=True,
        nullable=False
    )

    password_hash = db.Column(
        db.String(255),
        nullable=False
    )

    rol_id = db.Column(
        db.Integer,
        db.ForeignKey(
            "roles.id",
            ondelete="RESTRICT"
        ),
        nullable=False,
        index=True
    )

    empleado_id = db.Column(
        db.Integer,
        db.ForeignKey(
            "empleados.id",
            ondelete="RESTRICT"
        ),
        unique=True,
        nullable=True
    )

    activo = db.Column(
        db.Boolean,
        nullable=False,
        default=True,
        server_default=db.true()
    )

    ultimo_acceso = db.Column(
        db.DateTime
    )

    fecha_creacion = db.Column(
        db.DateTime,
        server_default=func.now(),
        nullable=False
    )

    fecha_actualizacion = db.Column(
        db.DateTime,
        server_default=func.now(),
        onupdate=func.now(),
        nullable=False
    )

    # Relaciones
    rol = db.relationship(
        "Rol",
        back_populates="usuarios"
    )

    empleado = db.relationship(
        "Empleado",
        back_populates="usuario"
    )

    # Gestión de contraseñas
    def establecer_password(self, password):

        if not password or len(password) < 8:
            raise ValueError(
                "La contraseña debe contener al menos 8 caracteres."
            )

        self.password_hash = generate_password_hash(password)

    def verificar_password(self, password):
        return check_password_hash(
            self.password_hash,
            password
        )

    # Estado de autenticación
    @property
    def is_active(self):
        return bool(
            self.activo
            and self.rol
            and self.rol.activo
            and (
                self.empleado is None
                or self.empleado.activo
            )
        )

    @property
    def es_administrador(self):
        return bool(
            self.is_active
            and self.rol.nombre.lower() == "administrador"
        )

    @property
    def es_supervisor(self):
        return bool(
            self.is_active
            and self.rol.nombre.lower() == "supervisor"
        )

    @property
    def nombre_visible(self):

        if self.empleado:
            return self.empleado.nombre_completo

        return self.username

    def __repr__(self):
        return f"<Usuario {self.username}>"


@login_manager.user_loader
def cargar_usuario(usuario_id):

    try:
        usuario = db.session.get(
            Usuario,
            int(usuario_id)
        )

    except (ValueError, TypeError):
        return None

    if usuario and usuario.is_active:
        return usuario

    return None