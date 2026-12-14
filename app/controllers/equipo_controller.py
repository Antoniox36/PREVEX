from flask import (
    Blueprint,
    render_template,
    request,
    flash,
    redirect,
    url_for,
    current_app
)

from sqlalchemy.exc import (
    SQLAlchemyError,
    IntegrityError
)

from app.extensions import db

from app.models import (
    Empresa,
    Equipo,
    Empleado
)

from app.forms.equipo_form import (
    EquipoForm,
    EntregaForm
)

from app.services.equipo_service import (
    guardar,
    historial
)

from app.services.inventario import (
    registrar_entrega
)

from app.services.empleado_service import (
    personal
)

from app.services.dashboard_service import panel

from app.utils.decorators import (
    roles_requeridos,
    administrador_requerido
)


equipos_bp = Blueprint(
    "equipos",
    __name__,
    url_prefix="/equipos"
)


consulta = roles_requeridos(
    "Administrador",
    "Supervisor"
)


def vista(nombre, **ctx):

    return render_template(
        f"equipos/{nombre}.html",

        empresa=db.session.get(
            Empresa,
            1
        ),

        datos=panel(),

        **ctx
    )


# ==========================================
# INVENTARIO
# ==========================================

@equipos_bp.get("")
@consulta
def index():

    q = request.args.get(
        "q",
        ""
    ).strip().casefold()

    lista = []

    for e in db.session.scalars(
        db.select(Equipo)
        .order_by(Equipo.nombre)
    ):

        if q not in (
            f"{e.codigo} {e.nombre}"
        ).casefold():

            continue

        if (
            request.args.get("bajo")
            and e.disponible >= e.stock_minimo
        ):

            continue

        avisos = sum(

            s in ("Vencida", "Próxima")

            for _, s in historial(e)
        )

        lista.append(
            (e, avisos)
        )

    return vista(
        "index",
        lista=lista
    )


# ==========================================
# DETALLE E HISTORIAL
# ==========================================

@equipos_bp.get("/<int:id>")
@consulta
def detalle(id):

    e = db.get_or_404(
        Equipo,
        id
    )

    return vista(
        "detalle",
        e=e,
        filas=historial(e)
    )


# ==========================================
# REGISTRO Y REABASTECIMIENTO
# ==========================================

@equipos_bp.route(
    "/nuevo",
    methods=["GET", "POST"]
)

@equipos_bp.route(
    "/<int:id>/editar",
    methods=["GET", "POST"]
)

@administrador_requerido
def editar(id=None):

    e = (
        db.get_or_404(Equipo, id)
        if id is not None
        else None
    )

    return procesar(
        e,
        EquipoForm(obj=e),
        "formulario"
    )


# ==========================================
# ENTREGA A EMPLEADOS
# ==========================================

@equipos_bp.route(
    "/<int:id>/entrega",
    methods=["GET", "POST"]
)
@consulta
def entrega(id):

    e = db.get_or_404(
        Equipo,
        id
    )

    form = EntregaForm()

    activos = (
        personal()
        .where(
            Empleado.activo.is_(True)
        )
        .order_by(
            Empleado.apellidos
        )
    )

    form.empleado_id.choices = [

        (0, "Seleccione un empleado")

    ] + [

        (
            x.id,
            f"{x.nombre_completo} · {x.codigo}"
        )

        for x in db.session.scalars(activos)
    ]

    return procesar(
        e,
        form,
        "entrega"
    )


# ==========================================
# PROCESAMIENTO
# ==========================================

def procesar(e, form, plantilla):

    if form.validate_on_submit():

        try:

            if plantilla == "entrega":

                registrar_entrega(
                    e.id,
                    form.empleado_id.data,
                    form.cantidad.data,
                    form.fecha_entrega.data,
                    form.fecha_renovacion.data
                )

                fila = e

            else:

                fila = guardar(
                    e,
                    form
                )

            db.session.commit()

        except ValueError as error:

            db.session.rollback()

            flash(
                str(error),
                "warning"
            )

        except IntegrityError:

            db.session.rollback()

            flash(
                "Revise los datos y compruebe "
                "que el código sea único.",
                "danger"
            )

        except SQLAlchemyError:

            db.session.rollback()

            current_app.logger.exception(
                "Error de inventario"
            )

            flash(
                "No se pudo guardar la operación.",
                "danger"
            )

        else:

            flash(
                "Operación registrada correctamente.",
                "success"
            )

            return redirect(
                url_for(
                    "equipos.detalle",
                    id=fila.id
                )
            )

    return vista(
        plantilla,
        e=e,
        form=form
    )