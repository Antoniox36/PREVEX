from datetime import date

from flask import (
    Blueprint,
    abort,
    url_for
)

from app.extensions import db

from app.models import (
    Area,
    Inspeccion,
    Hallazgo,
    Riesgo
)

from app.forms.seguimiento_form import (
    Agenda,
    Revision,
    Resultado
)

from app.services.empleado_service import catalogo

from app.services.gestion_seguimiento import (
    acceso,
    vista,
    personas,
    consulta,
    obtener,
    guardar
)


inspecciones_bp = bp = Blueprint(

    "inspecciones",

    __name__,

    url_prefix="/inspecciones"
)


# ==========================================
# LISTADO DE INSPECCIONES
# ==========================================

@bp.get("")
@acceso
def index():

    q = consulta(Inspeccion).order_by(

        Inspeccion.fecha_realizada.is_not(None),

        Inspeccion.fecha_programada,

        Inspeccion.id
    )

    return vista(

        "inspecciones/index",

        "Inspecciones",

        filas=db.session.scalars(q)
    )


# ==========================================
# PROGRAMAR INSPECCIÓN
# ==========================================

@bp.route(
    "/nueva",
    methods=["GET", "POST"]
)
@acceso
def nueva():

    f = Agenda()

    f.area.choices = [

        (a.id, a.nombre)

        for a in catalogo(Area)

        if a.activo
    ]

    f.persona.choices = personas()

    if f.validate_on_submit():

        if f.fecha.data >= date.today():

            return guardar(

                Inspeccion(

                    area_id=f.area.data,

                    inspector_id=f.persona.data,

                    fecha_programada=f.fecha.data
                ),

                bp.name
            )

        f.fecha.errors.append(
            "Elige hoy o una fecha futura."
        )

    return vista(

        "inspecciones/formulario",

        "Programar inspección",

        f=f,

        volver=url_for(".index")
    )


# ==========================================
# DETALLE
# ==========================================

@bp.get("/<int:id>")
@acceso
def detalle(id):

    return vista(

        "inspecciones/detalle",

        f"Inspección #{id}",

        i=obtener(
            Inspeccion,
            id
        )
    )


# ==========================================
# REALIZAR INSPECCIÓN
# ==========================================

@bp.route(
    "/<int:id>/realizar",
    methods=["GET", "POST"]
)
@acceso
def realizar(id):

    i = obtener(
        Inspeccion,
        id
    )

    if i.fecha_realizada:

        abort(409)

    f = Revision()

    if f.validate_on_submit():

        if (
            i.fecha_programada
            <= f.fecha.data
            <= date.today()
        ):

            i.fecha_realizada = f.fecha.data

            i.observaciones = f.notas.data

            return guardar(
                i,
                bp.name
            )

        f.fecha.errors.append(

            "La fecha debe estar entre "
            "la programada y hoy."
        )

    return vista(

        "inspecciones/formulario",

        f"Realizar inspección #{id} · {i.area.nombre}",

        f=f,

        volver=url_for(
            ".detalle",
            id=id
        )
    )


# ==========================================
# REGISTRAR HALLAZGO
# ==========================================

@bp.route(
    "/<int:id>/hallazgo",
    methods=["GET", "POST"]
)
@acceso
def hallazgo(id):

    i = obtener(
        Inspeccion,
        id
    )

    if not i.fecha_realizada:

        abort(409)

    f = Resultado()

    q = consulta(Riesgo).where(

        Riesgo.area_id == i.area_id
    )

    f.riesgo.choices = [

        (0, "Sin riesgo asociado")

    ] + [

        (r.id, r.descripcion)

        for r in db.session.scalars(q)
    ]

    if f.validate_on_submit():

        return guardar(

            Hallazgo(

                inspeccion_id=id,

                riesgo_id=f.riesgo.data or None,

                descripcion=f.notas.data
            ),

            bp.name,

            id
        )

    return vista(

        "inspecciones/formulario",

        f"Registrar hallazgo · {i.area.nombre}",

        f=f,

        volver=url_for(
            ".detalle",
            id=id
        )
    )