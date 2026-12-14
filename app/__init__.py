from pathlib import Path

from flask import (
    Flask,
    redirect,
    url_for,
    flash
)

from flask_login import current_user

from flask_wtf.csrf import CSRFError

from config import Config

from app.extensions import (
    db,
    migrate,
    login_manager,
    csrf
)


def create_app(config_class=Config):

    app = Flask(
        __name__,
        instance_relative_config=True
    )

    app.config.from_object(config_class)

    # ==========================================
    # VALIDACIÓN DE CONFIGURACIÓN
    # ==========================================

    if not app.config.get("SECRET_KEY") or (
        app.config["SECRET_KEY"]
        == "REEMPLAZAR_CON_CLAVE_SEGURA"
    ):

        raise RuntimeError(
            "Debe configurar SECRET_KEY "
            "en el archivo .env"
        )

    # ==========================================
    # DIRECTORIO LOCAL
    # ==========================================

    Path(app.instance_path).mkdir(
        parents=True,
        exist_ok=True
    )

    # ==========================================
    # BASE DE DATOS
    # ==========================================

    db.init_app(app)

    from app import models

    migrate.init_app(
        app,
        db,
        render_as_batch=True
    )

    # ==========================================
    # AUTENTICACIÓN
    # ==========================================

    login_manager.init_app(app)

    login_manager.login_view = "auth.login"

    login_manager.login_message = (
        "Debe iniciar sesión para acceder al sistema."
    )

    login_manager.login_message_category = "warning"

    login_manager.session_protection = "strong"

    # ==========================================
    # PROTECCIÓN CSRF
    # ==========================================

    csrf.init_app(app)

    # ==========================================
    # REGISTRO DE CONTROLADORES
    # ==========================================

    from app.controllers import registrar_controladores

    registrar_controladores(app)

    # ==========================================
    # VARIABLES GLOBALES DE LAS PLANTILLAS
    # ==========================================

    @app.context_processor
    def variables_globales():

        return {
            "app_name": app.config["APP_NAME"],
            "app_version": app.config["APP_VERSION"]
        }

    # ==========================================
    # ERRORES DE FORMULARIOS
    # ==========================================

    @app.errorhandler(CSRFError)
    def manejar_error_csrf(error):

        flash(
            "El formulario ha expirado o es inválido. "
            "Inténtelo nuevamente.",
            "warning"
        )

        if current_user.is_authenticated:

            return redirect(
                url_for("dashboard.index")
            )

        return redirect(
            url_for("auth.login")
        )

    # ==========================================
    # CABECERAS DE RESPUESTA
    # ==========================================

    @app.after_request
    def configurar_respuesta(response):

        response.headers["X-Content-Type-Options"] = (
            "nosniff"
        )

        response.headers["X-Frame-Options"] = "DENY"

        response.headers["Referrer-Policy"] = (
            "same-origin"
        )

        if response.mimetype == "text/html":

            response.headers["Cache-Control"] = (
                "no-store"
            )

        return response

    return app