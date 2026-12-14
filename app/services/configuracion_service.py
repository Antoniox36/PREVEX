import hmac

from flask import (
    current_app,
    session,
    flash
)

from flask_login import (
    current_user,
    user_logged_in,
    logout_user
)

from sqlalchemy.exc import SQLAlchemyError

from wtforms import SelectChoice

from app.extensions import db

from app.models import (
    Empleado,
    Rol
)

from app.services.empleado_service import personal


# ==========================================
# CONTROL DE SESIONES
# ==========================================

def firma(u):

    dato = (
        f"{u.id}:"
        f"{u.rol_id}:"
        f"{u.password_hash}"
    )

    return hmac.digest(

        current_app.secret_key.encode(),

        dato.encode(),

        "sha256"

    ).hex()


@user_logged_in.connect
def al_entrar(sender, user, **kwargs):

    session["firma_acceso"] = firma(user)


def revisar_sesion():

    if "_user_id" in session and (

        not current_user.is_authenticated

        or session.get("firma_acceso")
        != firma(current_user)

    ):

        logout_user()

        session.clear()


# ==========================================
# EMPLEADOS Y ROLES DISPONIBLES
# ==========================================

def opciones(f):

    roles = db.select(Rol).where(

        Rol.activo.is_(True),

        Rol.nombre.in_([
            "Supervisor",
            "Administrador"
        ])

    ).order_by(

        Rol.nombre.desc()
    )

    f.rol_id.choices = [

        SelectChoice(
            str(r.id),
            r.nombre
        )

        for r in db.session.scalars(roles)
    ]


    if hasattr(f, "empleado_id"):

        q = personal().where(

            Empleado.activo.is_(True),

            ~Empleado.usuario.has()

        ).order_by(

            Empleado.apellidos
        )


        f.empleado_id.choices = [

            SelectChoice(
                "0",
                "Selecciona un empleado"
            )

        ] + [

            SelectChoice(

                str(e.id),

                f"{e.nombre_completo} · {e.codigo}"
            )

            for e in db.session.scalars(q)
        ]


        f.rol_id.choices.insert(

            0,

            SelectChoice(
                "0",
                "Selecciona un rol"
            )
        )


# ==========================================
# VERIFICACIÓN DE CONTRASEÑA
# ==========================================

def confirmar(f):

    if not f.validate_on_submit():

        return False

    if not current_user.verificar_password(
        f.actual.data
    ):

        f.actual.errors.append(

            "La contraseña de administrador "
            "es incorrecta."
        )

        return False

    return True


# ==========================================
# GUARDADO DE INFORMACIÓN
# ==========================================

def guardar():

    try:

        db.session.commit()

        flash(
            "Cambios guardados.",
            "success"
        )

        return True

    except SQLAlchemyError:

        db.session.rollback()

        flash(

            "No se pudo guardar. Revisa los datos "
            "y las cuentas existentes.",

            "danger"
        )

        return False