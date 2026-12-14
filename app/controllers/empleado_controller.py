from flask import (
    Blueprint,
    request,
    render_template,
    flash,
    redirect,
    url_for
)

from flask_wtf import FlaskForm

from sqlalchemy.exc import IntegrityError

from app.extensions import db

from app.models import (
    Empresa,
    Area,
    Puesto,
    Empleado
)

from app.forms.empleado_form import (
    EmpleadoForm
)

from app.services.empleado_service import (
    catalogo,
    personal,
    buscar,
    historial
)

from app.services.dashboard_service import panel

from app.utils.decorators import (
    administrador_requerido,
    roles_requeridos
)


empleados_bp = Blueprint(
    "empleados",
    __name__,
    url_prefix="/personal"
)


consulta = roles_requeridos(
    "Administrador",
    "Supervisor"
)


def vista(nombre, **contexto):

    return render_template(
        f"empleados/{nombre}.html",

        empresa=db.session.get(
            Empresa,
            1
        ),

        datos=panel(),

        **contexto
    )


# ==========================================
# LISTADO DE EMPLEADOS
# ==========================================

@empleados_bp.get("")
@consulta
def index():

    q = request.args.get(
        "q",
        ""
    ).strip().casefold()

    estado = request.args.get(
        "estado"
    )

    sentencia = personal()

    for clave in (
        "area_id",
        "puesto_id"
    ):

        valor = request.args.get(
            clave,
            type=int
        )

        if valor:

            sentencia = sentencia.filter_by(
                **{clave: valor}
            )

    if estado in ("1", "0"):

        sentencia = sentencia.filter_by(
            activo=estado == "1"
        )

    lista = [

        e

        for e in db.session.scalars(
            sentencia.order_by(
                Empleado.apellidos
            )
        )

        if q in (
            f"{e.codigo} {e.nombre_completo}"
        ).casefold()
    ]

    return vista(
        "index",

        lista=lista,

        areas=catalogo(Area),

        puestos=catalogo(Puesto)
    )


# ==========================================
# EXPEDIENTE INDIVIDUAL
# ==========================================

@empleados_bp.get("/<int:id>")
@consulta
def expediente(id):

    e = buscar(id)

    return vista(
        "expediente",

        e=e,

        grupos=historial(id),

        accion=FlaskForm()
    )


# ==========================================
# REGISTRO Y EDICIÓN
# ==========================================

@empleados_bp.route(
    "/nuevo",
    methods=["GET", "POST"]
)

@empleados_bp.route(
    "/<int:id>/editar",
    methods=["GET", "POST"]
)

@administrador_requerido
def editar(id=None):

    e = buscar(id) if id is not None else None

    form = EmpleadoForm(
        obj=e
    )

    for campo, modelo in [

        (form.area_id, Area),

        (form.puesto_id, Puesto)

    ]:

        campo.choices = [

            (x.id, x.nombre)

            for x in catalogo(modelo)

            if x.activo
        ]

    if form.validate_on_submit():

        fila = e or Empleado(
            activo=True
        )

        for clave in (
            "codigo",
            "nombres",
            "apellidos",
            "area_id",
            "puesto_id"
        ):

            setattr(
                fila,
                clave,
                form[clave].data
            )

        db.session.add(fila)

        try:

            db.session.commit()

        except IntegrityError:

            db.session.rollback()

            form.codigo.errors.append(
                "Revise el código duplicado "
                "y las asignaciones."
            )

        else:

            flash(
                "Empleado guardado correctamente.",
                "success"
            )

            return redirect(
                url_for(
                    "empleados.expediente",
                    id=fila.id
                )
            )

    return vista(
        "formulario",

        form=form,

        e=e
    )


# ==========================================
# ACTIVAR Y DESACTIVAR
# ==========================================

@empleados_bp.post("/<int:id>/estado")
@administrador_requerido
def estado(id):

    e = buscar(id)

    if not FlaskForm().validate_on_submit():

        return "Solicitud inválida", 400

    if e.usuario is not None:

        flash(
            "El empleado tiene una cuenta vinculada.",
            "warning"
        )

    elif not e.activo and not (
        e.area.activo and e.puesto.activo
    ):

        flash(
            "Asigne un área y un puesto activos "
            "antes de reactivar.",
            "warning"
        )

    else:

        e.activo = not e.activo

        db.session.commit()

        flash(
            "Estado actualizado.",
            "success"
        )

    return redirect(
        url_for(
            "empleados.expediente",
            id=id
        )
    )