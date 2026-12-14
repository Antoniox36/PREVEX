from datetime import date

from flask import (
    Blueprint,
    render_template,
    request,
    redirect,
    url_for,
    flash,
    current_app
)

from sqlalchemy.exc import SQLAlchemyError

from app.extensions import db

from app.models import (
    Empresa,
    Riesgo
)

from app.forms.riesgo_form import RiesgoForm

from app.services.dashboard_service import panel

from app.services.riesgo_service import (
    obtener_areas,
    obtener_categorias,
    preparar_formulario,
    consultar_riesgos,
    guardar_riesgo,
    obtener_estadisticas
)

from app.utils.decorators import roles_requeridos


riesgos_bp = Blueprint(
    "riesgos",
    __name__,
    url_prefix="/riesgos"
)


@riesgos_bp.get("")
@roles_requeridos("Administrador", "Supervisor")
def index():

    busqueda = request.args.get(
        "q", ""
    ).strip()

    area_id = request.args.get(
        "area", type=int
    )

    categoria_id = request.args.get(
        "categoria", type=int
    )

    nivel = request.args.get(
        "nivel", ""
    )

    estado = request.args.get(
        "estado", ""
    )

    riesgos = consultar_riesgos(
        busqueda=busqueda,
        area_id=area_id,
        nivel=nivel,
        estado=estado,
        categoria_id=categoria_id
    )

    return render_template(
        "riesgos/index.html",

        empresa=db.session.get(Empresa, 1),

        datos=panel(),

        riesgos=riesgos,

        areas=obtener_areas(),

        categorias=obtener_categorias(),

        estadisticas=obtener_estadisticas(riesgos),

        busqueda=busqueda,

        area_id=area_id,

        categoria_id=categoria_id,

        nivel=nivel,

        estado=estado
    )


@riesgos_bp.route(
    "/nuevo",
    methods=["GET", "POST"]
)
@roles_requeridos("Administrador", "Supervisor")
def nuevo():

    return procesar_formulario()


@riesgos_bp.route(
    "/<int:riesgo_id>/editar",
    methods=["GET", "POST"]
)
@roles_requeridos("Administrador", "Supervisor")
def editar(riesgo_id):

    riesgo = db.get_or_404(
        Riesgo,
        riesgo_id
    )

    return procesar_formulario(riesgo)


def procesar_formulario(riesgo=None):

    formulario = RiesgoForm(obj=riesgo)

    preparar_formulario(
        formulario,
        riesgo
    )

    if formulario.validate_on_submit():

        try:

            guardar_riesgo(
                formulario,
                riesgo
            )

            mensaje = (
                "Riesgo actualizado correctamente."
                if riesgo
                else "Riesgo registrado correctamente."
            )

            flash(mensaje, "success")

            return redirect(
                url_for("riesgos.index")
            )

        except SQLAlchemyError:

            current_app.logger.exception(
                "Error al guardar el riesgo."
            )

            flash(
                "No fue posible guardar el riesgo.",
                "danger"
            )

    return render_template(
        "riesgos/formulario.html",

        empresa=db.session.get(Empresa, 1),

        datos=panel(),

        form=formulario,

        riesgo=riesgo,

        hoy=date.today().isoformat()
    )