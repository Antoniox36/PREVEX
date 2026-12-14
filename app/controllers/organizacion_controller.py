from flask import (
    Blueprint,
    render_template,
    request,
    redirect,
    url_for,
    flash,
    abort,
    current_app
)

from sqlalchemy.exc import SQLAlchemyError

from app.extensions import db
from app.models import Empresa

from app.forms.organizacion_form import (
    AreaForm,
    PuestoForm,
    EstadoOrganizacionForm
)

from app.services.dashboard_service import panel

from app.services.organizacion_service import (
    consultar_registros,
    obtener_registro,
    guardar_registro,
    cambiar_estado,
    calcular_estadisticas,
    empleados_activos
)

from app.utils.decorators import (
    roles_requeridos,
    administrador_requerido
)


organizacion_bp = Blueprint(
    "organizacion",
    __name__,
    url_prefix="/organizacion"
)


CONFIGURACION = {

    "areas": {
        "titulo": "Áreas de trabajo",
        "singular": "área",
        "descripcion": (
            "Administración de las áreas de trabajo "
            "de la empresa"
        ),
        "icono": "layers",
        "formulario": AreaForm
    },

    "puestos": {
        "titulo": "Puestos de trabajo",
        "singular": "puesto",
        "descripcion": (
            "Administración de los puestos "
            "y funciones del personal"
        ),
        "icono": "briefcase-business",
        "formulario": PuestoForm
    }
}


def obtener_configuracion(tipo):

    if tipo not in CONFIGURACION:

        abort(404)

    return CONFIGURACION[tipo]


@organizacion_bp.get("/<tipo>")
@roles_requeridos("Administrador", "Supervisor")
def index(tipo):

    configuracion = obtener_configuracion(tipo)

    busqueda = request.args.get(
        "q", ""
    ).strip()

    estado = request.args.get(
        "estado", ""
    )

    registros = consultar_registros(
        tipo,
        busqueda,
        estado
    )

    return render_template(
        "organizacion/index.html",

        empresa=db.session.get(Empresa, 1),

        datos=panel(),

        tipo=tipo,

        config_modulo=configuracion,

        registros=registros,

        estadisticas=calcular_estadisticas(
            registros
        ),

        empleados_activos=empleados_activos,

        busqueda=busqueda,

        estado=estado,

        estado_form=EstadoOrganizacionForm()
    )


@organizacion_bp.route(
    "/<tipo>/nuevo",
    methods=["GET", "POST"]
)
@administrador_requerido
def nuevo(tipo):

    obtener_configuracion(tipo)

    return procesar_formulario(tipo)


@organizacion_bp.route(
    "/<tipo>/<int:registro_id>/editar",
    methods=["GET", "POST"]
)
@administrador_requerido
def editar(tipo, registro_id):

    obtener_configuracion(tipo)

    registro = obtener_registro(
        tipo,
        registro_id
    )

    return procesar_formulario(
        tipo,
        registro
    )


def procesar_formulario(tipo, registro=None):

    configuracion = obtener_configuracion(tipo)

    formulario = configuracion["formulario"](
        obj=registro
    )

    if formulario.validate_on_submit():

        try:

            guardar_registro(
                tipo,
                formulario,
                registro
            )

            flash(
                "Cambios guardados correctamente."
                if registro
                else "Registro creado correctamente.",
                "success"
            )

            return redirect(
                url_for(
                    "organizacion.index",
                    tipo=tipo
                )
            )

        except ValueError as error:

            formulario.nombre.errors.append(
                str(error)
            )

        except SQLAlchemyError:

            db.session.rollback()

            current_app.logger.exception(
                "Error al guardar organización."
            )

            flash(
                "No fue posible guardar el registro.",
                "danger"
            )

    return render_template(
        "organizacion/formulario.html",

        empresa=db.session.get(Empresa, 1),

        datos=panel(),

        tipo=tipo,

        config_modulo=configuracion,

        registro=registro,

        form=formulario
    )


@organizacion_bp.post(
    "/<tipo>/<int:registro_id>/estado"
)
@administrador_requerido
def estado(tipo, registro_id):

    obtener_configuracion(tipo)

    formulario = EstadoOrganizacionForm()

    if not formulario.validate_on_submit():

        abort(400)

    registro = obtener_registro(
        tipo,
        registro_id
    )

    try:

        activo = cambiar_estado(registro)

        flash(
            "Registro activado correctamente."
            if activo
            else "Registro desactivado correctamente.",
            "success"
        )

    except ValueError as error:

        flash(
            str(error),
            "warning"
        )

    except SQLAlchemyError:

        db.session.rollback()

        current_app.logger.exception(
            "Error al cambiar estado."
        )

        flash(
            "No se pudo cambiar el estado.",
            "danger"
        )

    return redirect(
        url_for(
            "organizacion.index",
            tipo=tipo
        )
    )