"""Inspecciones, hallazgos y seguimiento de medidas."""
from app.extensions import db


class Inspeccion(db.Model):
    __tablename__ = "inspecciones"
    id = db.Column(db.Integer, primary_key=True)
    area_id = db.Column(db.ForeignKey("areas.id"), nullable=False, index=True)
    inspector_id = db.Column(db.ForeignKey("empleados.id"), nullable=False)
    fecha_programada = db.Column(db.Date, nullable=False)
    fecha_realizada = db.Column(db.Date)
    observaciones = db.Column(db.Text)
    area = db.relationship("Area")
    inspector = db.relationship("Empleado")
    hallazgos = db.relationship("Hallazgo", back_populates="inspeccion", passive_deletes="all")

    @property
    def estado(self):
        return "Realizada" if self.fecha_realizada else "Programada"


class Hallazgo(db.Model):
    __tablename__ = "hallazgos"
    id = db.Column(db.Integer, primary_key=True)
    inspeccion_id = db.Column(db.ForeignKey("inspecciones.id"), nullable=False, index=True)
    riesgo_id = db.Column(db.ForeignKey("riesgos.id"), index=True)
    descripcion = db.Column(db.Text, nullable=False)
    inspeccion = db.relationship("Inspeccion", back_populates="hallazgos")
    riesgo = db.relationship("Riesgo")
    __table_args__ = (
        db.CheckConstraint("trim(descripcion) <> ''", name="ck_hallazgo_descripcion"),
    )


class MedidaCorrectiva(db.Model):
    __tablename__ = "medidas_correctivas"
    id = db.Column(db.Integer, primary_key=True)
    riesgo_id = db.Column(db.ForeignKey("riesgos.id"), index=True)
    incidente_id = db.Column(db.ForeignKey("incidentes.id"), index=True)
    hallazgo_id = db.Column(db.ForeignKey("hallazgos.id"), index=True)
    responsable_id = db.Column(db.ForeignKey("empleados.id"), nullable=False, index=True)
    descripcion = db.Column(db.Text, nullable=False)
    fecha_asignacion = db.Column(db.Date, nullable=False)
    fecha_limite = db.Column(db.Date, nullable=False, index=True)
    solucion = db.Column(db.Text)
    fecha_ejecucion = db.Column(db.Date)
    verificador_id = db.Column(db.ForeignKey("empleados.id"))
    fecha_verificacion = db.Column(db.Date)
    riesgo = db.relationship("Riesgo")
    incidente = db.relationship("Incidente")
    hallazgo = db.relationship("Hallazgo")
    responsable = db.relationship("Empleado", foreign_keys=[responsable_id])
    verificador = db.relationship("Empleado", foreign_keys=[verificador_id])

    __table_args__ = (
        db.CheckConstraint(
            "(riesgo_id IS NOT NULL) + (incidente_id IS NOT NULL) + "
            "(hallazgo_id IS NOT NULL) = 1", name="ck_medida_origen"),
        db.CheckConstraint("trim(descripcion) <> ''", name="ck_medida_descripcion"),
        db.CheckConstraint("fecha_limite >= fecha_asignacion", name="ck_medida_plazo"),
        db.CheckConstraint(
            "(fecha_ejecucion IS NULL AND solucion IS NULL) OR "
            "(fecha_ejecucion IS NOT NULL AND fecha_ejecucion >= fecha_asignacion "
            "AND solucion IS NOT NULL AND trim(solucion) <> '')", name="ck_medida_solucion"),
        db.CheckConstraint(
            "(fecha_verificacion IS NULL AND verificador_id IS NULL) OR "
            "(fecha_verificacion IS NOT NULL AND verificador_id IS NOT NULL "
            "AND fecha_ejecucion IS NOT NULL AND fecha_verificacion >= fecha_ejecucion)",
            name="ck_medida_verificacion"),
    )

    @property
    def estado(self):
        if self.fecha_verificacion:
            return "Cerrada"
        if self.fecha_ejecucion:
            return "Por verificar"
        return "Pendiente"

    def vencida(self, fecha_consulta):
        return self.fecha_verificacion is None and fecha_consulta > self.fecha_limite
