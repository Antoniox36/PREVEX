"""Riesgos, eventos y personas involucradas."""
from app.extensions import db


class CategoriaRiesgo(db.Model):
    __tablename__ = "categorias_riesgo"
    id = db.Column(db.Integer, primary_key=True)
    nombre = db.Column(db.String(90, collation="NOCASE"), nullable=False, unique=True)
    descripcion = db.Column(db.Text)
    __table_args__ = (db.CheckConstraint("trim(nombre) <> ''", name="ck_categoria_nombre"),)


class Riesgo(db.Model):
    __tablename__ = "riesgos"
    id = db.Column(db.Integer, primary_key=True)
    area_id = db.Column(db.ForeignKey("areas.id"), nullable=False, index=True)
    categoria_id = db.Column(db.ForeignKey("categorias_riesgo.id"), nullable=False, index=True)
    descripcion = db.Column(db.Text, nullable=False)
    fecha_identificacion = db.Column(db.Date, nullable=False)
    probabilidad = db.Column(db.Integer, nullable=False)
    severidad = db.Column(db.Integer, nullable=False)
    estado = db.Column(db.String(20), nullable=False, default="Abierto")
    area = db.relationship("Area")
    categoria = db.relationship("CategoriaRiesgo")
    __table_args__ = (
        db.CheckConstraint("trim(descripcion) <> ''", name="ck_riesgo_descripcion"),
        db.CheckConstraint("probabilidad IN (1,2,3,4,5)", name="ck_probabilidad"),
        db.CheckConstraint("severidad IN (1,2,3,4,5)", name="ck_severidad"),
        db.CheckConstraint("estado IN ('Abierto','En seguimiento','Controlado')", name="ck_estado_riesgo"),
    )

    @property
    def puntaje(self):
        return self.probabilidad * self.severidad

    @property
    def nivel(self):
        """Escala interna de la demostración académica."""
        if self.puntaje <= 4:
            return "Bajo"
        if self.puntaje <= 9:
            return "Moderado"
        if self.puntaje <= 15:
            return "Alto"
        return "Crítico"


class Incidente(db.Model):
    __tablename__ = "incidentes"
    id = db.Column(db.Integer, primary_key=True)
    area_id = db.Column(db.ForeignKey("areas.id"), nullable=False, index=True)
    riesgo_id = db.Column(db.ForeignKey("riesgos.id"), index=True)
    fecha_hora = db.Column(db.DateTime, nullable=False)
    tipo = db.Column(db.String(20), nullable=False)
    descripcion = db.Column(db.Text, nullable=False)
    accion_inmediata = db.Column(db.Text)
    area = db.relationship("Area")
    riesgo = db.relationship("Riesgo")
    participantes = db.relationship("IncidenteEmpleado", back_populates="incidente",
                                    passive_deletes="all")
    __table_args__ = (
        db.CheckConstraint("tipo IN ('Accidente','Incidente')", name="ck_evento_tipo"),
        db.CheckConstraint("trim(descripcion) <> ''", name="ck_evento_descripcion"),
    )


class IncidenteEmpleado(db.Model):
    __tablename__ = "incidente_empleados"
    incidente_id = db.Column(db.ForeignKey("incidentes.id"), primary_key=True)
    empleado_id = db.Column(db.ForeignKey("empleados.id"), primary_key=True)
    participacion = db.Column(db.String(20), nullable=False)
    incidente = db.relationship("Incidente", back_populates="participantes")
    empleado = db.relationship("Empleado")
    __table_args__ = (
        db.CheckConstraint("participacion IN ('Afectado','Testigo','Informante')",
                           name="ck_participacion"),
    )
