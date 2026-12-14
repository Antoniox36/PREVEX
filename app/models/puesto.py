from app.extensions import db
from sqlalchemy import func


class Puesto(db.Model):

    __tablename__ = "puestos"

    __table_args__ = (
        db.UniqueConstraint(
            "empresa_id",
            "nombre",
            name="uq_puesto_empresa_nombre"
        ),
        db.CheckConstraint(
            "length(trim(nombre)) > 0",
            name="ck_puesto_nombre"
        ),
    )

    id = db.Column(
        db.Integer,
        primary_key=True
    )

    empresa_id = db.Column(
        db.Integer,
        db.ForeignKey(
            "empresa.id",
            ondelete="RESTRICT"
        ),
        nullable=False,
        index=True
    )

    nombre = db.Column(
        db.String(100, collation="NOCASE"),
        nullable=False
    )

    descripcion = db.Column(
        db.Text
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

    fecha_actualizacion = db.Column(
        db.DateTime,
        server_default=func.now(),
        onupdate=func.now(),
        nullable=False
    )

    # Relaciones
    empresa = db.relationship(
        "Empresa",
        back_populates="puestos"
    )

    empleados = db.relationship(
        "Empleado",
        back_populates="puesto",
        passive_deletes="all"
    )

    def __repr__(self):
        return f"<Puesto {self.nombre}>"