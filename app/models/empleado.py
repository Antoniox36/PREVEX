from app.extensions import db
from sqlalchemy import func


class Empleado(db.Model):

    __tablename__ = "empleados"

    __table_args__ = (
        db.CheckConstraint(
            "length(trim(codigo)) > 0",
            name="ck_empleado_codigo"
        ),
        db.CheckConstraint(
            "length(trim(nombres)) > 0",
            name="ck_empleado_nombres"
        ),
        db.CheckConstraint(
            "length(trim(apellidos)) > 0",
            name="ck_empleado_apellidos"
        ),
    )

    id = db.Column(
        db.Integer,
        primary_key=True
    )

    codigo = db.Column(
        db.String(20, collation="NOCASE"),
        unique=True,
        nullable=False
    )

    nombres = db.Column(
        db.String(100),
        nullable=False
    )

    apellidos = db.Column(
        db.String(100),
        nullable=False
    )

    area_id = db.Column(
        db.Integer,
        db.ForeignKey(
            "areas.id",
            ondelete="RESTRICT"
        ),
        nullable=False,
        index=True
    )

    puesto_id = db.Column(
        db.Integer,
        db.ForeignKey(
            "puestos.id",
            ondelete="RESTRICT"
        ),
        nullable=False,
        index=True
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
    area = db.relationship(
        "Area",
        back_populates="empleados"
    )

    puesto = db.relationship(
        "Puesto",
        back_populates="empleados"
    )

    usuario = db.relationship(
        "Usuario",
        back_populates="empleado",
        uselist=False,
        passive_deletes="all"
    )

    # Propiedades calculadas
    @property
    def nombre_completo(self):
        return f"{self.nombres} {self.apellidos}"

    @property
    def estado(self):
        return "Activo" if self.activo else "Inactivo"

    def __repr__(self):
        return f"<Empleado {self.codigo}: {self.nombre_completo}>"