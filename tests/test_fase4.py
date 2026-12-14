from datetime import date
from unittest import TestCase
from unittest.mock import patch

from flask import Flask
from sqlalchemy import text

from app.extensions import db

from app.models import Usuario, Empresa

from app.services.demostracion import (
    cargar,
    comprobar_base
)

from app.services.resumen import resumen


class Demo(TestCase):

    def setUp(self):

        app = Flask(__name__)

        app.config["SQLALCHEMY_DATABASE_URI"] = (
            "sqlite:///:memory:"
        )

        db.init_app(app)

        contexto = app.app_context()
        contexto.push()

        self.addCleanup(contexto.pop)

        db.session.execute(
            text("PRAGMA foreign_keys=ON")
        )

        db.create_all()

        self.args = (
            "solo-prueba-A",
            "solo-prueba-B",
            date(2026, 12, 14)
        )

    def test_indicadores(self):

        self.assertTrue(
            cargar(*self.args)
        )

        esperado = {
            "empleados_activos": 15,
            "riesgos_registrados": 6,
            "eventos_registrados": 3,
            "equipos_bajo_minimo": 1,
            "inspecciones_programadas": 2,
            "medidas_pendientes": 2,
            "por_verificar": 1,
            "cerradas": 2,
            "vencidas_sin_cerrar": 2
        }

        self.assertEqual(
            resumen(self.args[2]),
            esperado
        )

        for i, nombre in enumerate(
            ("admin", "supervisor")
        ):

            usuario = db.session.scalar(
                db.select(Usuario).filter_by(
                    username=nombre
                )
            )

            self.assertTrue(
                usuario.verificar_password(
                    self.args[i]
                )
            )

            self.assertFalse(
                usuario.verificar_password(
                    self.args[1 - i]
                )
            )

    def test_conservar(self):

        cargar(*self.args)

        empresa = db.session.get(Empresa, 1)

        empresa.nombre = "Modificada"

        db.session.commit()

        self.assertFalse(
            cargar(*self.args)
        )

        self.assertEqual(
            db.session.get(Empresa, 1).nombre,
            "Modificada"
        )

    def test_revertir(self):

        with patch(
            "app.services.demostracion.registrar_entrega",
            side_effect=RuntimeError("simulado")
        ):

            with self.assertRaisesRegex(
                RuntimeError,
                "simulado"
            ):

                cargar(*self.args)

        self.assertTrue(
            comprobar_base()
        )