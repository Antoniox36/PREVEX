"""Inventario acumulado y entregas de equipos de protección."""
from app.extensions import db


class Equipo(db.Model):
    __tablename__ = "equipos"
    id = db.Column(db.Integer, primary_key=True)
    codigo = db.Column(db.String(30, collation="NOCASE"), unique=True, nullable=False)
    nombre = db.Column(db.String(120), nullable=False)
    unidades_ingresadas = db.Column(db.Integer, nullable=False, default=0)
    stock_minimo = db.Column(db.Integer, nullable=False, default=0)
    entregas = db.relationship("EntregaEquipo", back_populates="equipo", passive_deletes="all")
    __table_args__ = (
        db.CheckConstraint("trim(nombre) <> '' AND trim(codigo) <> ''", name="ck_equipo_datos"),
        db.CheckConstraint("typeof(unidades_ingresadas)='integer' AND unidades_ingresadas>=0",
                           name="ck_ingresos"),
        db.CheckConstraint("typeof(stock_minimo)='integer' AND stock_minimo>=0", name="ck_minimo"),
    )

    @property
    def disponible(self):
        return self.unidades_ingresadas - sum(e.cantidad for e in self.entregas)


class EntregaEquipo(db.Model):
    __tablename__ = "entregas_equipos"
    id = db.Column(db.Integer, primary_key=True)
    equipo_id = db.Column(db.ForeignKey("equipos.id"), nullable=False, index=True)
    empleado_id = db.Column(db.ForeignKey("empleados.id"), nullable=False, index=True)
    cantidad = db.Column(db.Integer, nullable=False)
    fecha_entrega = db.Column(db.Date, nullable=False)
    fecha_renovacion = db.Column(db.Date)
    equipo = db.relationship("Equipo", back_populates="entregas")
    empleado = db.relationship("Empleado")
    __table_args__ = (
        db.CheckConstraint("typeof(cantidad)='integer' AND cantidad>0", name="ck_cantidad_entrega"),
        db.CheckConstraint("fecha_renovacion IS NULL OR fecha_renovacion>fecha_entrega",
                           name="ck_fecha_renovacion"),
    )
