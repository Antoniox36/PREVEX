from datetime import date

from app.extensions import db

from app.models import (
    Empleado,
    Riesgo,
    Incidente,
    Equipo,
    EntregaEquipo,
    Inspeccion,
    MedidaCorrectiva
)

from app.services.empleado_service import personal

from app.services.gestion_seguimiento import consulta


def datos_reporte(tipo, areas, desde, hasta):

    ids = {
        a.id for a in areas
    }


    def incluir(area, fecha):

        return (

            area in ids

            and

            (desde or date.min)
            <= fecha
            <= (hasta or date.max)

        )


    def registros(modelo):

        return db.session.scalars(

            consulta(modelo).order_by(
                modelo.id
            )

        ).all()


    def ubicacion(m):

        return (

            m.hallazgo.inspeccion

            if m.hallazgo

            else m.incidente or m.riesgo

        ).area


    # ==========================================
    # INVENTARIO
    # ==========================================

    if tipo == "inventario":

        columnas = (
            "Código|Equipo|Ingresadas|Entregadas|"
            "Disponibles|Mínimo|Estado"
        )

        filas = [

            [
                e.codigo,

                e.nombre,

                e.unidades_ingresadas,

                e.unidades_ingresadas - e.disponible,

                e.disponible,

                e.stock_minimo,

                "Bajo"
                if e.disponible < e.stock_minimo
                else "Normal"
            ]

            for e in db.session.scalars(

                db.select(Equipo).order_by(
                    Equipo.nombre
                )
            )
        ]

        return columnas, filas


    # ==========================================
    # PERSONAL Y RESUMEN
    # ==========================================

    if tipo in ("personal", "resumen"):

        gente = db.session.scalars(

            personal().where(

                Empleado.area_id.in_(ids)

            ).order_by(

                Empleado.apellidos
            )

        ).all()


        if tipo == "personal":

            columnas = (
                "Código|Empleado|Área|Puesto|Estado"
            )

            filas = [

                [
                    e.codigo,

                    e.nombre_completo,

                    e.area.nombre,

                    e.puesto.nombre,

                    e.estado
                ]

                for e in gente
            ]

            return columnas, filas


        filas = []

        riesgos = registros(Riesgo)

        eventos = registros(Incidente)

        visitas = registros(Inspeccion)

        medidas = registros(MedidaCorrectiva)


        for a in areas:

            ms = [

                m for m in medidas

                if ubicacion(m).id == a.id
            ]

            filas.append([

                a.nombre,

                sum(

                    e.activo

                    for e in gente

                    if e.area_id == a.id
                ),

                sum(

                    r.area_id == a.id

                    for r in riesgos
                ),

                sum(

                    x.area_id == a.id

                    for x in eventos
                ),

                sum(

                    i.area_id == a.id

                    and not i.fecha_realizada

                    for i in visitas
                ),

                len(ms),

                sum(

                    m.estado == "Cerrada"

                    for m in ms
                ),

                sum(

                    m.vencida(date.today())

                    for m in ms
                )
            ])


        if filas:

            filas.append([

                "Total",

                *[
                    sum(c)

                    for c in list(
                        zip(*filas)
                    )[1:]
                ]
            ])


        columnas = (

            "Área|Personal activo|Riesgos|Eventos|"
            "Inspecciones programadas|Medidas|"
            "Cerradas|Vencidas"
        )

        return columnas, filas


    # ==========================================
    # MATRIZ DE RIESGOS
    # ==========================================

    if tipo == "riesgos":

        columnas = (

            "ID|Área|Riesgo|Categoría|Fecha|"
            "Probabilidad|Severidad|Puntaje|"
            "Nivel|Estado"
        )

        filas = [

            [
                r.id,

                r.area.nombre,

                r.descripcion,

                r.categoria.nombre,

                r.fecha_identificacion,

                r.probabilidad,

                r.severidad,

                r.puntaje,

                r.nivel,

                r.estado
            ]

            for r in registros(Riesgo)

            if incluir(
                r.area_id,
                r.fecha_identificacion
            )
        ]

        return columnas, filas


    # ==========================================
    # ACCIDENTES E INCIDENTES
    # ==========================================

    if tipo == "incidentes":

        columnas = (

            "ID|Fecha y hora|Tipo|Área|"
            "Descripción|Acción inmediata|"
            "Participantes"
        )

        filas = [

            [
                x.id,

                x.fecha_hora,

                x.tipo,

                x.area.nombre,

                x.descripcion,

                x.accion_inmediata,

                len(x.participantes)
            ]

            for x in registros(Incidente)

            if incluir(

                x.area_id,

                x.fecha_hora.date()
            )
        ]

        return columnas, filas


    # ==========================================
    # ENTREGAS DE EQUIPOS
    # ==========================================

    if tipo == "entregas":

        columnas = (

            "Equipo|Empleado|Área actual|"
            "Cantidad|Entrega|Renovación"
        )

        filas = [

            [
                x.equipo.nombre,

                x.empleado.nombre_completo,

                x.empleado.area.nombre,

                x.cantidad,

                x.fecha_entrega,

                x.fecha_renovacion
            ]

            for x in db.session.scalars(

                db.select(
                    EntregaEquipo

                ).order_by(

                    EntregaEquipo.id
                )
            )

            if incluir(

                x.empleado.area_id,

                x.fecha_entrega
            )
        ]

        return columnas, filas


    # ==========================================
    # INSPECCIONES Y HALLAZGOS
    # ==========================================

    if tipo == "inspecciones":

        columnas = (

            "ID|Área|Inspector|Programada|"
            "Realizada|Estado|Observaciones|"
            "Hallazgos"
        )

        filas = [

            [
                i.id,

                i.area.nombre,

                i.inspector.nombre_completo,

                i.fecha_programada,

                i.fecha_realizada,

                i.estado,

                i.observaciones,

                " / ".join(

                    f"#{h.id} {h.descripcion}"

                    for h in i.hallazgos
                )
            ]

            for i in registros(Inspeccion)

            if incluir(

                i.area_id,

                i.fecha_programada
            )
        ]

        return columnas, filas


    # ==========================================
    # MEDIDAS CORRECTIVAS
    # ==========================================

    filas = []

    for m in registros(MedidaCorrectiva):

        a = ubicacion(m)

        if incluir(
            a.id,
            m.fecha_asignacion
        ):

            origen = (

                m.hallazgo

                or m.incidente

                or m.riesgo
            )

            filas.append([

                m.id,

                a.nombre,

                f"{type(origen).__name__} #{origen.id}",

                m.descripcion,

                m.responsable.nombre_completo,

                m.fecha_asignacion,

                m.fecha_limite,

                m.estado + (

                    " · Vencida"

                    if m.vencida(date.today())

                    else ""
                ),

                m.solucion,

                m.verificador.nombre_completo
                if m.verificador
                else None,

                m.fecha_verificacion
            ])


    columnas = (

        "ID|Área|Origen|Medida|Responsable|"
        "Asignada|Plazo|Estado|Solución|"
        "Verificó|Cierre"
    )

    return columnas, filas