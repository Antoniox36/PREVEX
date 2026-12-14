import sqlite3

from contextlib import closing

from io import BytesIO

from pathlib import Path

from tempfile import TemporaryDirectory

from app.extensions import db


def respaldo():

    """
    Genera una copia consistente de SQLite
    y verifica su integridad antes de descargarla.
    """

    origen = (

        db.session
        .connection()
        .connection
        .driver_connection
    )


    with TemporaryDirectory() as carpeta:

        ruta = Path(carpeta) / "prevex.sqlite3"


        with closing(

            sqlite3.connect(ruta)

        ) as copia:

            origen.backup(copia)

            resultado = copia.execute(

                "PRAGMA integrity_check"

            ).fetchall()


            if resultado != [("ok",)]:

                raise sqlite3.DatabaseError(
                    "Copia inválida"
                )


        return BytesIO(
            ruta.read_bytes()
        )