from flask import (
    Blueprint,
    request,
    render_template,
    flash,
    redirect,
    url_for,
    current_app
)

from sqlalchemy.exc import SQLAlchemyError

from app.extensions import db

from app.models import (
    Empresa,
    Area,
    Riesgo,
    Incidente,
    Empleado
)

from app.forms.incidente_form import (
    EventoForm,
    ROLES
)

from app.services.dashboard_service import panel

from app.services.empleado_service import (
    catalogo,
    personal
)

from app.services.incidente_service import guardar

from app.utils.decorators import (
    roles_requeridos,
    administrador_requerido
)


incidentes_bp = Blueprint(
    "incidentes",
    __name__,
    url_prefix="/incidentes"
)


consulta = roles_requeridos(
    "Administrador",
    "Supervisor"
)


def vista(nombre, **ctx):

    return render_template(
        f"incidentes/{nombre}.html",

        datos=panel(),

        empresa=db.session.get(
            Empresa,
            1
        ),

        **ctx
    )


def eventos():

    return db.select(Incidente).where(
        Incidente.area.has(
            empresa_id=1
        )
    )


def obtener(id):

    return db.one_or_404(
        eventos().where(
            Incidente.id == id
        )
    )


# ==========================================
# LISTADO
# ==========================================

@incidentes_bp.get("")
@consulta
def index():

    q = request.args.get(
        "q",
        ""
    ).strip().casefold()

    tipo = request.args.get(
        "tipo"
    )

    sentencia = eventos().order_by(
        Incidente.fecha_hora.desc(),
        Incidente.id.desc()
    )

    if tipo:

        sentencia = sentencia.where(
            Incidente.tipo == tipo
        )

    lista = [

        e

        for e in db.session.scalars(
            sentencia
        )

        if q in (
            f"{e.descripcion} {e.area.nombre}"
        ).casefold()
    ]

    return vista(
        "index",
        lista=lista
    )


# ==========================================
# DETALLE
# ==========================================

@incidentes_bp.get("/<int:id>")
@consulta
def detalle(id):

    return vista(
        "detalle",
        e=obtener(id)
    )


# ==========================================
# REGISTRO
# ==========================================

@incidentes_bp.route(
    "/nuevo",
    methods=["GET", "POST"]
)
@consulta
def nuevo():

    return procesar(None)


# ==========================================
# EDICIÓN
# ==========================================

@incidentes_bp.route(
    "/<int:id>/editar",
    methods=["GET", "POST"]
)
@administrador_requerido
def editar(id):

    return procesar(
        obtener(id)
    )


# ==========================================
# PROCESAMIENTO DEL FORMULARIO
# ==========================================

def procesar(e):

    form = EventoForm(obj=e)

    areas = [

        a

        for a in catalogo(Area)

        if a.activo or (
            e and e.area_id == a.id
        )
    ]

    form.area_id.choices = [
        (a.id, a.nombre)
        for a in areas
    ]

    riesgos = db.session.scalars(

        db.select(Riesgo)

        .where(
            Riesgo.area_id.in_(
                [a.id for a in areas]
            )
        )

        .order_by(
            Riesgo.descripcion
        )

    ).all()

    form.riesgo_id.choices = [

        (0, "Sin riesgo asociado")

    ] + [

        (r.id, r.descripcion)
        for r in riesgos
    ]

    roles = {

        p.empleado_id: p.participacion

        for p in e.participantes

    } if e else {}

    personas = [

        x

        for x in db.session.scalars(
            personal().order_by(
                Empleado.apellidos
            )
        )

        if x.activo or x.id in roles
    ]

    if request.method == "POST":

        roles = {

            x.id: request.form[f"rol_{x.id}"]

            for x in personas

            if request.form.get(
                f"rol_{x.id}"
            )
        }

    if form.validate_on_submit():

        try:

            fila = guardar(
                e,
                form,
                roles
            )

        except ValueError as error:

            flash(
                str(error),
                "warning"
            )

        except SQLAlchemyError:

            db.session.rollback()

            current_app.logger.exception(
                "Error al guardar evento"
            )

            flash(
                "No se pudo guardar el evento.",
                "danger"
            )

        else:

            flash(
                "Evento guardado correctamente.",
                "success"
            )

            return redirect(
                url_for(
                    "incidentes.detalle",
                    id=fila.id
                )
            )

    return vista(
        "formulario",

        form=form,

        e=e,

        personas=personas,

        roles=roles,

        opciones=ROLES,

        mapa={
            r.id: r.area_id
            for r in riesgos
        }
    )