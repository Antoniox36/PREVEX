import os

from datetime import timedelta
from pathlib import Path

from dotenv import load_dotenv


BASE_DIR = Path(__file__).resolve().parent

load_dotenv(BASE_DIR / ".env")


class Config:

    # ==========================================
    # INFORMACIÓN DEL SISTEMA
    # ==========================================

    APP_NAME = "PREVEX"

    APP_VERSION = "1.0.0"

    APP_DESCRIPTION = (
        "Sistema de Gestión de Seguridad "
        "y Prevención de Riesgos Laborales"
    )

    # ==========================================
    # CONFIGURACIÓN DEL SERVIDOR
    # ==========================================

    SECRET_KEY = os.getenv("SECRET_KEY")

    APP_HOST = os.getenv(
        "APP_HOST",
        "127.0.0.1"
    )

    APP_PORT = int(
        os.getenv("APP_PORT", "5000")
    )

    DEBUG = (
        os.getenv("APP_DEBUG", "False").lower()
        == "true"
    )

    # ==========================================
    # BASE DE DATOS
    # ==========================================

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

    # ==========================================
    # SESIONES
    # ==========================================

    SESSION_COOKIE_NAME = "prevex_session"

    SESSION_COOKIE_HTTPONLY = True

    SESSION_COOKIE_SAMESITE = "Lax"

    # Aplicación local mediante HTTP
    SESSION_COOKIE_SECURE = False

    SESSION_REFRESH_EACH_REQUEST = True

    PERMANENT_SESSION_LIFETIME = timedelta(
        hours=2
    )

 # ==========================================
    # PROTECCIÓN CSRF
    # ==========================================

    WTF_CSRF_ENABLED = True

    # Tiempo de validez del token en segundos
    # 2 horas = 7200 segundos

    WTF_CSRF_TIME_LIMIT = 7200

    # ==========================================
    # ARCHIVOS
    # ==========================================

    MAX_CONTENT_LENGTH = 5 * 1024 * 1024

    # ==========================================
    # PAGINACIÓN
    # ==========================================

    ITEMS_PER_PAGE = 10