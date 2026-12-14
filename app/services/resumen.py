from datetime import date

from app.extensions import db

from app.models import (
    Empleado,
    Riesgo,
    Incidente,
    Equipo,
    Inspeccion,
    MedidaCorrectiva
)


def resumen(hoy=None):

    hoy = hoy or date.today()

    def filas(modelo):
        return db.session.scalars(
            db.select(modelo)
        ).all()

    medidas = filas(MedidaCorrectiva)

    return {

        "empleados_activos": sum(
            e.activo
            for e in filas(Empleado)
        ),

        "riesgos_registrados": len(
            filas(Riesgo)
        ),

        "eventos_registrados": len(
            filas(Incidente)
        ),

        "equipos_bajo_minimo": sum(
            e.disponible < e.stock_minimo
            for e in filas(Equipo)
        ),

        "inspecciones_programadas": sum(
            i.estado == "Programada"
            for i in filas(Inspeccion)
        ),

        "medidas_pendientes": sum(
            m.estado == "Pendiente"
            for m in medidas
        ),

        "por_verificar": sum(
            m.estado == "Por verificar"
            for m in medidas
        ),

        "cerradas": sum(
            m.estado == "Cerrada"
            for m in medidas
        ),

        "vencidas_sin_cerrar": sum(
            m.vencida(hoy)
            for m in medidas
        )
    }