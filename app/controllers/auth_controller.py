from flask import (
    Blueprint,
    render_template,
    redirect,
    url_for,
    flash,
    session,
    current_app
)

from flask_login import (
    login_user,
    logout_user,
    login_required,
    current_user
)

from sqlalchemy.exc import SQLAlchemyError

from app.forms.auth_form import LoginForm
from app.services.auth_service import AuthService
from app.extensions import db
from app.models import Empresa


auth_bp = Blueprint(
    "auth",
    __name__
)


@auth_bp.get("/")
def inicio():

    if current_user.is_authenticated:

        return redirect(
            url_for("dashboard.index")
        )

    return redirect(
        url_for("auth.login")
    )


@auth_bp.route(
    "/login",
    methods=["GET", "POST"]
)
def login():

    # Evitar iniciar sesión nuevamente

    if current_user.is_authenticated:

        return redirect(
            url_for("dashboard.index")
        )

    form = LoginForm()

    empresa = db.session.get(Empresa, 1)

    if form.validate_on_submit():

        try:

            usuario = AuthService.autenticar(
                form.username.data,
                form.password.data
            )

            if usuario is None:

                flash(
                    "Usuario o contraseña incorrectos.",
                    "danger"
                )

                return render_template(
                    "auth/login.html",
                    form=form,
                    empresa=empresa
                )

            # Registrar último acceso

            AuthService.registrar_acceso(usuario)

            # Limpiar la sesión anterior

            session.clear()

            # Iniciar nueva sesión

            if not login_user(
                usuario,
                remember=False,
                fresh=True
            ):

                flash(
                    "No fue posible iniciar sesión.",
                    "danger"
                )

                return redirect(
                    url_for("auth.login")
                )

            session.permanent = True

            flash(
                f"Bienvenido, {usuario.nombre_visible}.",
                "success"
            )

            return redirect(
                url_for("dashboard.index")
            )

        except SQLAlchemyError:

            db.session.rollback()

            current_app.logger.exception(
                "Error durante la autenticación."
            )

            flash(
                "No fue posible procesar la solicitud. "
                "Inténtelo nuevamente.",
                "danger"
            )

            return redirect(
                url_for("auth.login")
            )

    return render_template(
        "auth/login.html",
        form=form,
        empresa=empresa
    )


@auth_bp.post("/logout")
@login_required
def logout():

    logout_user()

    session.clear()

    flash(
        "Sesión cerrada correctamente.",
        "success"
    )

    return redirect(
        url_for("auth.login")
    )