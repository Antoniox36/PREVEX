"""
PREVEX
Gestión de equipos de protección personal.
"""

from datetime import date, timedelta

from app.extensions import db

from app.models import Equipo


def guardar(e, form):

    fila = e or Equipo()

    fila.codigo = (
        form.codigo.data.strip().upper()
    )

    fila.nombre = (
        form.nombre.data.strip()
    )

    fila.stock_minimo = form.stock_minimo.data

    if e is None:

        fila.unidades_ingresadas = form.entrada.data

    elif form.entrada.data:

        fila.unidades_ingresadas = (
            Equipo.unidades_ingresadas
            + form.entrada.data
        )

    db.session.add(fila)

    return fila


def historial(e):

    hoy = date.today()

    vistos = set()

    filas = []

    for x in sorted(
        e.entregas,
        key=lambda x: (
            x.fecha_entrega,
            x.id
        ),
        reverse=True
    ):

        fecha = x.fecha_renovacion

        if x.empleado_id in vistos:

            estado = "Anterior"

        elif not fecha:

            estado = "Sin fecha"

        elif fecha < hoy:

            estado = "Vencida"

        elif fecha <= hoy + timedelta(days=7):

            estado = "Próxima"

        else:

            estado = "Programada"

        vistos.add(x.empleado_id)

        filas.append(
            (x, estado)
        )

    return filas