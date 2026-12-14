from pathlib import Path

from flask import Flask, jsonify
from sqlalchemy import text

from config import Config

from app.extensions import (
    db,
    migrate,
    login_manager,
    csrf
)


def create_app(config_class=Config):
    """Crea y configura la aplicación PREVEX."""

    app = Flask(
        __name__,
        instance_relative_config=True
    )

    # Cargar configuración
    app.config.from_object(config_class)

    # Validar clave de seguridad
    if not app.config.get("SECRET_KEY") or app.config[
        "SECRET_KEY"
    ] == "REEMPLAZAR_CON_CLAVE_SEGURA":
        raise RuntimeError(
            "Debe configurar SECRET_KEY en el archivo .env"
        )

    # Crear directorio de instancia
    Path(app.instance_path).mkdir(
        parents=True,
        exist_ok=True
    )

    # Inicializar extensiones
    db.init_app(app)

    migrate.init_app(
        app,
        db,
        render_as_batch=True
    )

    login_manager.init_app(app)
    csrf.init_app(app)

    # Configuración del inicio de sesión
    login_manager.login_message = (
        "Debe iniciar sesión para acceder al sistema."
    )

    login_manager.login_message_category = "warning"

    # Ruta temporal de comprobación
    @app.get("/")
    def inicio():
        return jsonify({
            "sistema": app.config["APP_NAME"],
            "version": app.config["APP_VERSION"],
            "estado": "Aplicación iniciada correctamente",
            "descripcion": app.config["APP_DESCRIPTION"]
        })

    # Comprobación temporal de la base de datos
    @app.get("/diagnostico")
    def diagnostico():
        try:
            resultado = db.session.execute(
                text("SELECT 1")
            ).scalar()

            llaves_foraneas = db.session.execute(
                text("PRAGMA foreign_keys")
            ).scalar()

            version_sqlite = db.session.execute(
                text("SELECT sqlite_version()")
            ).scalar()

            return jsonify({
                "sistema": "PREVEX",
                "conexion": resultado == 1,
                "motor": "SQLite",
                "version_sqlite": version_sqlite,
                "integridad_referencial": (
                    llaves_foraneas == 1
                )
            })

        except Exception:
            db.session.rollback()

            app.logger.exception(
                "Error de conexión con SQLite"
            )

            return jsonify({
                "conexion": False,
                "mensaje": "Error de conexión con la base de datos"
            }), 500

    return app