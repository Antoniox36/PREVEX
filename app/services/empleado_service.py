"""
PREVEX
Consultas de personal e historial laboral.
"""

from app.extensions import db

from app.models import (
    Area,
    Puesto,
    Empleado,
    IncidenteEmpleado,
    EntregaEquipo,
    Inspeccion,
    MedidaCorrectiva
)


def catalogo(modelo):

    return db.session.scalars(
        db.select(modelo)
        .filter_by(
            empresa_id=1
        )
        .order_by(
            modelo.nombre
        )
    ).all()


def personal():

    return db.select(Empleado).where(

        Empleado.area.has(
            empresa_id=1
        ),

        Empleado.puesto.has(
            empresa_id=1
        )
    )


def buscar(id):

    return db.one_or_404(
        personal().where(
            Empleado.id == id
        )
    )


def historial(id):

    def filas(modelo, clave):

        return db.session.scalars(
            db.select(modelo).where(
                clave == id
            )
        )

    grupos = {

        "Accidentes e incidentes": [

            (
                x.incidente.fecha_hora.date(),

                x.incidente.descripcion,

                f"{x.incidente.tipo} · {x.participacion}"
            )

            for x in filas(
                IncidenteEmpleado,
                IncidenteEmpleado.empleado_id
            )
        ],

        "Entregas de protección": [

            (
                x.fecha_entrega,

                x.equipo.nombre,

                f"Cantidad · {x.cantidad}"
            )

            for x in filas(
                EntregaEquipo,
                EntregaEquipo.empleado_id
            )
        ],

        "Inspecciones a cargo": [

            (
                x.fecha_realizada or x.fecha_programada,

                x.area.nombre,

                x.estado
            )

            for x in filas(
                Inspeccion,
                Inspeccion.inspector_id
            )
        ],

        "Medidas asignadas": [

            (
                x.fecha_asignacion,

                x.descripcion,

                x.estado
            )

            for x in filas(
                MedidaCorrectiva,
                MedidaCorrectiva.responsable_id
            )
        ]
    }

    for lista in grupos.values():

        lista.sort(
            key=lambda fila: fila[0],
            reverse=True
        )

    return grupos