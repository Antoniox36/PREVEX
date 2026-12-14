import os
import secrets
import sqlite3
import webbrowser

from contextlib import closing
from pathlib import Path
from threading import Event, Thread

from waitress import create_server, wasyncore


# ==========================================
# DIRECTORIO DE RECURSOS
# ==========================================

RAIZ = Path(__file__).resolve().parent


# ==========================================
# VERIFICACIÓN DE LA BASE DE DATOS
# ==========================================

def verificar(ruta):

    uri = ruta.resolve().as_uri() + "?mode=ro"

    with closing(
        sqlite3.connect(uri, uri=True)
    ) as con:

        integridad = con.execute(
            "PRAGMA integrity_check"
        ).fetchall()

        if integridad != [("ok",)]:

            raise ValueError(
                "La base de datos no supera "
                "la comprobación de integridad."
            )

        referencias = con.execute(
            "PRAGMA foreign_key_check"
        ).fetchone()

        if referencias:

            raise ValueError(
                "Hay referencias inválidas "
                "en la base de datos."
            )

        empresa = con.execute(
            "SELECT 1 FROM empresa WHERE id=1"
        ).fetchone()

        if not empresa:

            raise ValueError(
                "No se encontró la información empresarial."
            )

        administrador = con.execute(
            """
            SELECT 1
            FROM usuarios u

            JOIN roles r
                ON u.rol_id = r.id

            LEFT JOIN empleados e
                ON u.empleado_id = e.id

            WHERE u.activo = 1
              AND r.activo = 1
              AND r.nombre = 'Administrador'
              AND (
                  u.empleado_id IS NULL
                  OR e.activo = 1
              )
            """
        ).fetchone()

        if not administrador:

            raise ValueError(
                "No existe un administrador activo."
            )


# ==========================================
# COPIA SEGURA DE SQLITE
# ==========================================

def copiar(origen, destino):

    if destino.exists():

        raise FileExistsError(
            f"La base ya existe: {destino}"
        )

    temporal = destino.with_suffix(".tmp")

    temporal.unlink(missing_ok=True)

    uri = origen.resolve().as_uri() + "?mode=ro"

    with closing(
        sqlite3.connect(uri, uri=True)
    ) as con:

        con.execute(
            "VACUUM INTO ?",
            (str(temporal),)
        )

    verificar(temporal)

    temporal.rename(destino)


# ==========================================
# INICIO DEL SERVIDOR
# ==========================================

def iniciar(carpeta, semilla):

    from app import create_app
    from config import Config
    from sqlalchemy.engine import URL

    base = carpeta / "prevex.db"

    # Crear la base únicamente en el primer inicio

    if not base.exists():

        copiar(semilla, base)

    else:

        verificar(base)

    # Configuración independiente del desarrollo

    class Local(Config):

        SECRET_KEY = secrets.token_hex(32)

        DEBUG = False

        TESTING = False

        SQLALCHEMY_DATABASE_URI = URL.create(
            "sqlite",
            database=str(base)
        )

        SESSION_COOKIE_NAME = "prevex_escritorio"

        TRUSTED_HOSTS = ["127.0.0.1"]

    app = create_app(Local)

    canales = {}

    servidor = create_server(
        app,
        host="127.0.0.1",
        port=0,
        threads=4,
        map=canales
    )

    url = (
        f"http://127.0.0.1:"
        f"{servidor.effective_port}/login"
    )

    fin = Event()

    def atender():

        try:

            while not fin.is_set() and canales:

                wasyncore.loop(
                    timeout=0.2,
                    map=canales,
                    count=1
                )

        finally:

            servidor.task_dispatcher.shutdown(
                timeout=10
            )

            wasyncore.close_all(
                map=canales,
                ignore_all=True
            )

    hilo = Thread(
        target=atender,
        daemon=True
    )

    hilo.start()

    return url, fin, hilo


# ==========================================
# CONTROL DE EJECUCIONES SIMULTÁNEAS
# ==========================================

def bloquear(carpeta):

    con = sqlite3.connect(
        carpeta / "sesion.lock",
        timeout=0
    )

    try:

        con.execute("BEGIN EXCLUSIVE")

    except sqlite3.OperationalError as exc:

        con.close()

        raise RuntimeError(
            "PREVEX ya está abierto "
            "o la carpeta está bloqueada."
        ) from exc

    return con


# ==========================================
# VENTANA DE CONTROL
# ==========================================

def principal():

    import tkinter as tk

    from tkinter import messagebox

    ventana = tk.Tk()

    ventana.withdraw()

    try:

        carpeta = (
            Path(os.environ["LOCALAPPDATA"])
            / "PREVEX"
        )

        carpeta.mkdir(
            parents=True,
            exist_ok=True
        )

        with closing(bloquear(carpeta)):

            url, fin, hilo = iniciar(
                carpeta,
                RAIZ / "inicial.db"
            )

            try:

                ventana.title(
                    "PREVEX · Seguridad laboral"
                )

                ventana.configure(
                    bg="#102039",
                    padx=28,
                    pady=22
                )

                ventana.resizable(False, False)

                icono = tk.PhotoImage(
                    file=str(
                        RAIZ
                        / "app"
                        / "static"
                        / "img"
                        / "logo_prevex.png"
                    )
                )

                ventana.iconphoto(
                    True,
                    icono.subsample(20)
                )

                def texto(contenido, tamano):

                    tk.Label(
                        ventana,
                        text=contenido,
                        bg="#102039",
                        fg="white",
                        font=("Segoe UI", tamano)
                    ).pack(pady=5)

                def abrir():

                    if not webbrowser.open(url):

                        messagebox.showinfo(
                            "PREVEX",
                            "Abre en tu navegador " + url
                        )

                def cerrar():

                    confirmar = messagebox.askyesno(
                        "PREVEX",
                        "¿Deseas cerrar PREVEX?\n\n"
                        "Guarda antes tus cambios."
                    )

                    if confirmar:

                        ventana.quit()

                def revisar():

                    if not hilo.is_alive():

                        messagebox.showerror(
                            "PREVEX",
                            "El servidor se detuvo."
                        )

                        ventana.quit()

                    else:

                        ventana.after(
                            1000,
                            revisar
                        )

                texto("PREVEX", 22)

                texto(
                    "Servidor local en funcionamiento",
                    11
                )

                texto(url, 10)

                tk.Button(
                    ventana,
                    text="Abrir PREVEX",
                    command=abrir,
                    bg="#BC4600",
                    fg="white",
                    width=30,
                    pady=6
                ).pack(pady=10)

                texto(
                    "Minimiza esta ventana mientras "
                    "usas el sistema.",
                    10
                )

                tk.Button(
                    ventana,
                    text="Cerrar PREVEX",
                    command=cerrar
                ).pack(pady=6)

                ventana.protocol(
                    "WM_DELETE_WINDOW",
                    cerrar
                )

                ventana.deiconify()

                ventana.after(400, abrir)

                ventana.after(1000, revisar)

                ventana.mainloop()

            finally:

                fin.set()

                hilo.join()

    except Exception as exc:

        messagebox.showerror(
            "PREVEX",
            str(exc)
        )

    finally:

        ventana.destroy()


# ==========================================
# PUNTO DE ENTRADA
# ==========================================

if __name__ == "__main__":

    principal()