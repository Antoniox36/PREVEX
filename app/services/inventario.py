from sqlalchemy import update
from app.extensions import db
from app.models import Equipo, EntregaEquipo


def registrar_entrega(equipo_id, empleado_id, cantidad, fecha_entrega, fecha_renovacion=None):
    """El llamador confirma con commit o revierte con rollback."""
    if type(cantidad) is not int or cantidad <= 0:
        raise ValueError("Cantidad inválida")
    # Adquirir el bloqueo de escritura de SQLite antes de consultar el saldo.
    db.session.execute(update(Equipo).where(Equipo.id == equipo_id).values(
        unidades_ingresadas=Equipo.unidades_ingresadas))
    equipo = db.session.get(Equipo, equipo_id, populate_existing=True)
    if equipo is None:
        raise ValueError("Equipo inexistente")
    if cantidad > equipo.disponible:
        raise ValueError("Existencias insuficientes")
    entrega = EntregaEquipo(equipo=equipo, empleado_id=empleado_id, cantidad=cantidad,
                            fecha_entrega=fecha_entrega, fecha_renovacion=fecha_renovacion)
    db.session.add(entrega)
    db.session.flush()
    return entrega
