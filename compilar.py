import os
import subprocess
import sys

from pathlib import Path
from tempfile import TemporaryDirectory

from PIL import Image

from escritorio import copiar


# ==========================================
# DIRECTORIO PRINCIPAL
# ==========================================

RAIZ = Path(__file__).resolve().parent


# ==========================================
# COMPILACIÓN DE PREVEX
# ==========================================

def compilar():

    os.chdir(RAIZ)

    print()
    print("======================================")
    print("     PREVEX - COMPILACION")
    print("======================================")
    print()

    base = RAIZ / "instance" / "prevex.db"

    if not base.is_file():

        raise SystemExit(
            "No se encontró instance/prevex.db"
        )

    build = RAIZ / "build"

    build.mkdir(exist_ok=True)

    with TemporaryDirectory(dir=build) as tmp:

        # ==================================
        # PREPARAR BASE DE DEMOSTRACIÓN
        # ==================================

        print("Verificando base de datos...")

        inicial = Path(tmp) / "inicial.db"

        copiar(base, inicial)

        print("Base de datos verificada.")

        # ==================================
        # GENERAR ICONO DE WINDOWS
        # ==================================

        print("Generando icono de PREVEX...")

        icono = build / "prevex.ico"

        with Image.open(
            "app/static/img/logo_prevex.png"
        ) as img:

            img.convert("RGBA").save(
                icono,
                sizes=[
                    (16, 16),
                    (32, 32),
                    (48, 48),
                    (64, 64),
                    (128, 128),
                    (256, 256)
                ]
            )

        print("Icono generado correctamente.")

        # ==================================
        # CONFIGURAR PYINSTALLER
        # ==================================

        cmd = [

            sys.executable,

            "-m",
            "PyInstaller",

            "--noconfirm",

            "--clean",

            "--onefile",

            "--windowed",

            "--name",
            "PREVEX",

            "--specpath",
            str(build),

            "--icon",
            str(icono),

            "--add-data",
            f"{inicial}{os.pathsep}.",

            "--hidden-import",
            "sqlalchemy.dialects.sqlite.pysqlite",

            "--collect-data",
            "reportlab",

        ]

        # ==================================
        # INCLUIR PLANTILLAS Y RECURSOS
        # ==================================

        for nombre in ("templates", "static"):

            origen = RAIZ / "app" / nombre

            destino = f"app/{nombre}"

            cmd.extend([

                "--add-data",

                f"{origen}{os.pathsep}{destino}"

            ])

        # ==================================
        # GENERAR EJECUTABLE
        # ==================================

        print()
        print("Iniciando PyInstaller...")
        print()

        subprocess.run(

            cmd + [
                str(RAIZ / "escritorio.py")
            ],

            check=True

        )

    print()
    print("======================================")
    print("     COMPILACION FINALIZADA")
    print("======================================")
    print()
    print("Revisa la carpeta dist.")
    print()


# ==========================================
# PUNTO DE ENTRADA
# ==========================================

if __name__ == "__main__":

    compilar()