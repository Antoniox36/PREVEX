import os
from datetime import timedelta
from pathlib import Path

from dotenv import load_dotenv


# Directorio principal del proyecto
BASE_DIR = Path(__file__).resolve().parent

# Cargar variables de entorno
load_dotenv(BASE_DIR / ".env")


class Config:
    """Configuración general del sistema PREVEX."""

    # Información del sistema
    APP_NAME = "PREVEX"
    APP_VERSION = "1.0.0"
    APP_DESCRIPTION = (
        "Sistema de Gestión de Seguridad "
        "y Prevención de Riesgos Laborales"
    )

    # Seguridad
    SECRET_KEY = os.getenv("SECRET_KEY")

    # Configuración del servidor
    APP_HOST = os.getenv("APP_HOST", "127.0.0.1")
    APP_PORT = int(os.getenv("APP_PORT", "5000"))
    DEBUG = os.getenv("APP_DEBUG", "False").lower() == "true"

    # Base de datos
    SQLALCHEMY_DATABASE_URI = os.getenv(
        "DATABASE_URL",
        "sqlite:///prevex.db"
    )

    SQLALCHEMY_TRACK_MODIFICATIONS = False
    SQLALCHEMY_ECHO = False

    SQLALCHEMY_ENGINE_OPTIONS = {
        "connect_args": {
            "timeout": 15
        }
    }

    # Configuración de sesiones
    SESSION_COOKIE_HTTPONLY = True
    SESSION_COOKIE_SAMESITE = "Lax"
    PERMANENT_SESSION_LIFETIME = timedelta(hours=2)

    # Protección de formularios
    WTF_CSRF_ENABLED = True
    WTF_CSRF_TIME_LIMIT = timedelta(hours=2)

    # Tamaño máximo de archivos: 5 MB
    MAX_CONTENT_LENGTH = 5 * 1024 * 1024

    # Paginación
    ITEMS_PER_PAGE = 10