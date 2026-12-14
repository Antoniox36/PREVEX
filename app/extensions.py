import sqlite3

from flask_sqlalchemy import SQLAlchemy
from flask_login import LoginManager
from flask_migrate import Migrate
from flask_wtf.csrf import CSRFProtect

from sqlalchemy import event
from sqlalchemy.engine import Engine


# Base de datos
db = SQLAlchemy()

# Administración de migraciones
migrate = Migrate()

# Administración de sesiones
login_manager = LoginManager()

# Protección de formularios
csrf = CSRFProtect()


@event.listens_for(Engine, "connect")
def configurar_sqlite(dbapi_connection, connection_record):
    """
    Activa la integridad referencial y configura
    el tiempo de espera de SQLite.
    """

    if isinstance(dbapi_connection, sqlite3.Connection):
        cursor = dbapi_connection.cursor()

        try:
            cursor.execute("PRAGMA foreign_keys = ON")
            cursor.execute("PRAGMA busy_timeout = 15000")
        finally:
            cursor.close()