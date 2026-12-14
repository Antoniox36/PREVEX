"""
PREVEX
Servicio de estadísticas y seguimiento administrativo.
"""

from datetime import date, timedelta

from sqlalchemy.orm import joinedload, selectinload

from app.extensions import db

from app.models import (
    Area,
    Equipo,
    Inspeccion,
    MedidaCorrectiva,
    Riesgo
)

from app.services.resumen import resumen


def panel(hoy=None):

    hoy = hoy or date.today()

    datos = resumen(hoy)

    # ==========================================
    # DISTRIBUCIÓN DE RIESGOS
    # ==========================================

    areas = db.session.scalars(
        db.select(Area).order_by(Area.nombre)
    ).all()

    conteos = {
        area.id: 0
        for area in areas
    }

    niveles = {
        "Bajo": 0,
        "Moderado": 0,
        "Alto": 0,
        "Crítico": 0
    }

    destacados = []

    riesgos = db.session.scalars(
        db.select(Riesgo).options(
            joinedload(Riesgo.area)
        )
    ).all()

    for riesgo in riesgos:

        conteos[riesgo.area_id] += 1

        niveles[riesgo.nivel] += 1

        if (
            riesgo.estado != "Controlado"
            and riesgo.nivel in ("Alto", "Crítico")
        ):
            destacados.append(riesgo)

    destacados.sort(
        key=lambda riesgo: (
            -riesgo.puntaje,
            riesgo.id
        )
    )

    # ==========================================
    # INSPECCIONES
    # ==========================================

    inspecciones = db.session.scalars(
        db.select(Inspeccion)
        .options(
            joinedload(Inspeccion.area),
            joinedload(Inspeccion.inspector)
        )
        .where(
            Inspeccion.fecha_realizada.is_(None)
        )
        .order_by(
            Inspeccion.fecha_programada,
            Inspeccion.id
        )
    ).all()

    # ==========================================
    # NOTIFICACIONES
    # ==========================================

    avisos = []

    medidas = db.session.scalars(
        db.select(MedidaCorrectiva)
        .order_by(
            MedidaCorrectiva.fecha_limite,
            MedidaCorrectiva.id
        )
    ).all()

    for medida in medidas:

        if medida.vencida(hoy):

            avisos.append({
                "titulo": "Medida vencida",
                "detalle": medida.descripcion,
                "informacion": (
                    f"Venció el "
                    f"{medida.fecha_limite:%d/%m/%Y}"
                ),
                "icono": "clock-alert",
                "tipo": "danger"
            })

    equipos = db.session.scalars(
        db.select(Equipo)
        .options(
            selectinload(Equipo.entregas)
        )
        .order_by(Equipo.nombre)
    ).all()

    for equipo in equipos:

        if equipo.disponible < equipo.stock_minimo:

            avisos.append({
                "titulo": "Existencias bajas",
                "detalle": equipo.nombre,
                "informacion": (
                    f"Disponibles: {equipo.disponible} "
                    f"· Mínimo: {equipo.stock_minimo}"
                ),
                "icono": "package",
                "tipo": "warning"
            })

    for inspeccion in inspecciones:

        fecha = inspeccion.fecha_programada

        if fecha <= hoy + timedelta(days=7):

            atrasada = fecha < hoy

            avisos.append({
                "titulo": (
                    "Inspección atrasada"
                    if atrasada
                    else "Próxima inspección"
                ),
                "detalle": inspeccion.area.nombre,
                "informacion": (
                    f"Fecha: {fecha:%d/%m/%Y}"
                ),
                "icono": "calendar-clock",
                "tipo": (
                    "danger"
                    if atrasada
                    else "info"
                )
            })

    # ==========================================
    # CUMPLIMIENTO DE MEDIDAS
    # ==========================================

    total_medidas = (
        datos["medidas_pendientes"]
        + datos["por_verificar"]
        + datos["cerradas"]
    )

    porcentaje = (
        round(
            datos["cerradas"] * 100 / total_medidas,
            1
        )
        if total_medidas
        else 0
    )

    # ==========================================
    # RESULTADO GENERAL
    # ==========================================

    datos.update({

        "niveles": niveles,

        "areas": [
            (area.nombre, conteos[area.id])
            for area in areas
        ],

        "destacados": destacados[:3],

        "proximas": [
            inspeccion
            for inspeccion in inspecciones
            if inspeccion.fecha_programada >= hoy
        ][:3],

        "avisos": avisos,

        "total_avisos": len(avisos),

        "total_medidas": total_medidas,

        "porcentaje": porcentaje
    })

    return datos