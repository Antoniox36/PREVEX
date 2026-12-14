from app.extensions import db
from sqlalchemy import func


class Rol(db.Model):

    __tablename__ = "roles"

    __table_args__ = (
        db.CheckConstraint(
            "length(trim(nombre)) > 0",
            name="ck_rol_nombre"
        ),
    )

    id = db.Column(
        db.Integer,
        primary_key=True
    )

    nombre = db.Column(
        db.String(50, collation="NOCASE"),
        unique=True,
        nullable=False
    )

    descripcion = db.Column(
        db.String(250)
    )

    activo = db.Column(
        db.Boolean,
        nullable=False,
        default=True,
        server_default=db.true()
    )

    fecha_creacion = db.Column(
        db.DateTime,
        server_default=func.now(),
        nullable=False
    )

    # Relaciones
    usuarios = db.relationship(
        "Usuario",
        back_populates="rol",
        passive_deletes="all"
    )

    def __repr__(self):
        return f"<Rol {self.nombre}>"