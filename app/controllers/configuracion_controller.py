import sqlite3

from datetime import datetime

from flask import (
    Blueprint,
    abort,
    flash,
    redirect,
    send_file,
    url_for,
    session
)

from flask_login import (
    current_user,
    logout_user
)

from sqlalchemy.orm import aliased

from app.extensions import db

from app.models import (
    Empresa,
    Usuario,
    Rol
)

from app.forms.configuracion_form import (
    EmpresaForm,
    Confirmar,
    AltaForm,
    AccesoForm,
    ClaveForm
)

from app.services.configuracion_service import (
    opciones,
    confirmar,
    guardar,
    revisar_sesion
)

from app.services.gestion_seguimiento import vista

from app.services.respaldo_service import respaldo

from app.utils.decorators import (
    administrador_requerido
)


configuracion_bp = bp = Blueprint(

    "configuracion",

    __name__,

    url_prefix="/configuracion"
)


# ==========================================
# PROTECCIÓN DE SESIONES
# ==========================================

bp.before_app_request(
    revisar_sesion
)


@bp.before_request
@administrador_requerido
def proteger():

    pass


def volver():

    return redirect(
        url_for(".index")
    )


# ==========================================
# PÁGINA PRINCIPAL
# ==========================================

@bp.get("")
def index():

    usuarios = db.session.scalars(

        db.select(Usuario).order_by(
            Usuario.username
        )

    ).all()

    return vista(

        "configuracion/index",

        "Configuración",

        usuarios=usuarios,

        f=Confirmar()
    )


# ==========================================
# INFORMACIÓN EMPRESARIAL
# ==========================================

@bp.route(
    "/empresa",
    methods=["GET", "POST"]
)
def empresa():

    e = db.get_or_404(
        Empresa,
        1
    )

    f = EmpresaForm(
        obj=e
    )

    if f.validate_on_submit():

        f.populate_obj(e)

        if guardar():

            return volver()

    return vista(

        "configuracion/empresa",

        "Información empresarial",

        f=f
    )


# ==========================================
# CREAR USUARIO
# ==========================================

@bp.route(
    "/usuarios/nuevo",
    methods=["GET", "POST"]
)
def nuevo():

    f = AltaForm()

    opciones(f)

    if confirmar(f):

        existente = db.session.scalar(

            db.select(Usuario.id).filter_by(

                username=f.username.data
            )
        )

        if existente:

            f.username.errors.append(
                "Este usuario ya existe."
            )

        else:

            u = Usuario(

                username=f.username.data,

                empleado_id=f.empleado_id.data,

                rol_id=f.rol_id.data,

                activo=True
            )

            u.establecer_password(
                f.nueva.data
            )

            db.session.add(u)

            if guardar():

                return volver()

    return vista(

        "configuracion/usuario",

        "Crear usuario",

        f=f
    )


# ==========================================
# EDITAR ACCESO
# ==========================================

@bp.route(
    "/usuarios/<int:id>",
    methods=["GET", "POST"]
)
def acceso(id):

    if id == current_user.id:

        abort(403)

    u = db.get_or_404(
        Usuario,
        id
    )

    f = AccesoForm(
        obj=u
    )

    opciones(f)

    if confirmar(f):

        if (
            f.activo.data
            and u.empleado
            and not u.empleado.activo
        ):

            flash(

                "Primero activa al empleado en Personal.",

                "warning"
            )

        else:

            actor = aliased(Usuario)

            autorizado = db.select(

                actor.id

            ).where(

                actor.id == current_user.id,

                actor.activo.is_(True),

                actor.rol.has(
                    Rol.nombre == "Administrador"
                ),

                actor.password_hash
                == current_user.password_hash

            ).exists()


            cambio = db.update(

                Usuario

            ).where(

                Usuario.id == id,

                autorizado

            ).values(

                rol_id=f.rol_id.data,

                activo=f.activo.data

            ).execution_options(

                synchronize_session=False
            )


            if db.session.execute(cambio).rowcount != 1:

                db.session.rollback()

                abort(403)

            if guardar():

                return volver()

    return vista(

        "configuracion/usuario",

        "Acceso de " + u.username,

        f=f
    )


# ==========================================
# CONTRASEÑAS
# ==========================================

@bp.route(
    "/usuarios/<int:id>/clave",
    methods=["GET", "POST"]
)
def clave(id):

    u = db.get_or_404(
        Usuario,
        id
    )

    f = ClaveForm()

    if confirmar(f):

        if u.verificar_password(
            f.nueva.data
        ):

            f.nueva.errors.append(

                "Usa una contraseña diferente."
            )

        else:

            u.establecer_password(
                f.nueva.data
            )

            if guardar():

                if id == current_user.id:

                    logout_user()

                    session.clear()

                    flash(

                        "Contraseña actualizada. "
                        "Inicia sesión nuevamente.",

                        "success"
                    )

                    return redirect(
                        url_for("auth.login")
                    )

                return volver()

    return vista(

        "configuracion/password",

        "Contraseña de " + u.username,

        f=f
    )


# ==========================================
# DESCARGAR RESPALDO
# ==========================================

@bp.post("/respaldo")
def descargar():

    if not confirmar(Confirmar()):

        flash(

            "Confirma tu contraseña de administrador.",

            "danger"
        )

        return volver()


    try:

        archivo = respaldo()

    except (sqlite3.Error, OSError):

        flash(

            "No se pudo generar una copia verificada.",

            "danger"
        )

        return volver()


    nombre = (

        f"PREVEX_{datetime.now():%Y%m%d_%H%M%S}.sqlite3"
    )

    r = send_file(

        archivo,

        as_attachment=True,

        mimetype="application/octet-stream",

        download_name=nombre
    )

    r.cache_control.no_store = True

    return r