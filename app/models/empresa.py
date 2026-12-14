from app.extensions import db
from sqlalchemy import func


class Empresa(db.Model):

    __tablename__ = "empresa"

    __table_args__ = (
        db.CheckConstraint(
            "id = 1",
            name="ck_empresa_unica"
        ),
        db.CheckConstraint(
            "length(trim(nombre)) > 0",
            name="ck_empresa_nombre"
        ),
    )

    id = db.Column(
        db.Integer,
        primary_key=True
    )

    nombre = db.Column(
        db.String(150),
        nullable=False
    )

    actividad_economica = db.Column(
        db.String(200),
        nullable=False
    )

    direccion = db.Column(
        db.String(250)
    )

    municipio = db.Column(
        db.String(100)
    )

    departamento = db.Column(
        db.String(100)
    )

    telefono = db.Column(
        db.String(20)
    )

    correo = db.Column(
        db.String(150)
    )

    logo = db.Column(
        db.String(255)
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
    areas = db.relationship(
        "Area",
        back_populates="empresa",
        passive_deletes="all"
    )

    puestos = db.relationship(
        "Puesto",
        back_populates="empresa",
        passive_deletes="all"
    )

    def __repr__(self):
        return f"<Empresa {self.nombre}>"