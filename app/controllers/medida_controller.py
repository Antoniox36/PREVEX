from datetime import date

from flask import (
    Blueprint,
    abort,
    request,
    url_for
)

from flask_login import current_user

from flask_wtf import FlaskForm

from app.extensions import db

from app.models import MedidaCorrectiva as Medida

from app.forms.seguimiento_form import (
    Accion,
    Solucion
)

from app.services.gestion_seguimiento import (
    acceso,
    vista,
    personas,
    consulta,
    obtener,
    guardar,
    origenes
)

from app.utils.decorators import (
    administrador_requerido
)


medidas_bp = bp = Blueprint(

    "medidas",

    __name__,

    url_prefix="/medidas"
)


# ==========================================
# LISTADO
# ==========================================

@bp.get("")
@acceso
def index():

    q = consulta(Medida).order_by(

        Medida.fecha_verificacion.is_not(None),

        Medida.fecha_limite,

        Medida.id
    )

    return vista(

        "medidas/index",

        "Medidas correctivas",

        filas=db.session.scalars(q)
    )


# ==========================================
# ASIGNAR MEDIDA
# ==========================================

@bp.route(
    "/nueva",
    methods=["GET", "POST"]
)
@acceso
def nueva():

    f = Accion()

    f.persona.choices = personas()

    f.origen.choices = list(
        origenes()
    )

    if request.method == "GET":

        f.origen.data = request.args.get(
            "origen",
            ""
        )

    if f.validate_on_submit():

        if f.fecha.data >= date.today():

            tipo, clave = f.origen.data.split(
                ":"
            )

            m = Medida(

                responsable_id=f.persona.data,

                descripcion=f.notas.data,

                fecha_asignacion=date.today(),

                fecha_limite=f.fecha.data,

                **{
                    tipo + "_id": int(clave)
                }
            )

            return guardar(
                m,
                bp.name
            )

        f.fecha.errors.append(

            "El plazo no puede ser anterior a hoy."
        )

    return vista(

        "medidas/formulario",

        "Asignar medida",

        f=f,

        volver=url_for(".index")
    )


# ==========================================
# DETALLE
# ==========================================

@bp.get("/<int:id>")
@acceso
def detalle(id):

    m = obtener(
        Medida,
        id
    )

    return vista(

        "medidas/detalle",

        f"Medida #{id}",

        m=m,

        f=FlaskForm()
    )


# ==========================================
# REGISTRAR SOLUCIÓN
# ==========================================

@bp.route(
    "/<int:id>/solucion",
    methods=["GET", "POST"]
)
@acceso
def solucion(id):

    m = obtener(
        Medida,
        id
    )

    if (
        m.fecha_ejecucion
        or date.today() < m.fecha_asignacion
    ):

        abort(409)

    f = Solucion()

    if f.validate_on_submit():

        m.solucion = f.notas.data

        m.fecha_ejecucion = date.today()

        return guardar(
            m,
            bp.name
        )

    return vista(

        "medidas/formulario",

        f"Registrar solución · #{id}",

        f=f,

        medida=m,

        volver=url_for(
            ".detalle",
            id=id
        )
    )


# ==========================================
# VERIFICACIÓN ADMINISTRATIVA
# ==========================================

@bp.post("/<int:id>/cerrar")
@administrador_requerido
def cerrar(id):

    if not FlaskForm().validate_on_submit():

        abort(400)

    if not current_user.empleado_id:

        abort(403)

    m = obtener(
        Medida,
        id
    )

    if (
        m.estado != "Por verificar"
        or m.fecha_ejecucion > date.today()
    ):

        abort(409)

    m.verificador_id = current_user.empleado_id

    m.fecha_verificacion = date.today()

    return guardar(
        m,
        bp.name
    )