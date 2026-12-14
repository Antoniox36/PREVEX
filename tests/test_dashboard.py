import unittest

from datetime import date

from app import create_app
from app.extensions import db

from app.services.demostracion import cargar
from app.services.dashboard_service import panel

from config import Config


class ConfigPruebas(Config):

    TESTING = True

    SECRET_KEY = "clave-exclusiva-para-pruebas"

    SQLALCHEMY_DATABASE_URI = "sqlite:///:memory:"


class PruebasDashboard(unittest.TestCase):

    def setUp(self):

        self.app = create_app(ConfigPruebas)

        self.contexto = self.app.app_context()

        self.contexto.push()

        db.create_all()

        self.hoy = date(2026, 12, 14)

    def tearDown(self):

        db.session.remove()

        db.drop_all()

        db.engine.dispose()

        self.contexto.pop()

    def preparar_demo(self):

        cargar(
            "PruebaAdmin123",
            "PruebaSupervisor123",
            self.hoy
        )

        return panel(self.hoy)

    def test_dashboard_vacio(self):

        datos = panel(self.hoy)

        self.assertEqual(
            datos["riesgos_registrados"],
            0
        )

        self.assertEqual(
            datos["porcentaje"],
            0
        )

        self.assertEqual(
            datos["total_avisos"],
            0
        )

    def test_distribucion_niveles(self):

        datos = self.preparar_demo()

        self.assertEqual(
            sum(datos["niveles"].values()),
            6
        )

        self.assertEqual(
            set(datos["niveles"]),
            {
                "Bajo",
                "Moderado",
                "Alto",
                "Crítico"
            }
        )

    def test_distribucion_areas(self):

        datos = self.preparar_demo()

        total = sum(
            cantidad
            for nombre, cantidad in datos["areas"]
        )

        self.assertEqual(total, 6)

    def test_cumplimiento(self):

        datos = self.preparar_demo()

        self.assertEqual(
            datos["total_medidas"],
            5
        )

        self.assertEqual(
            datos["porcentaje"],
            40
        )

    def test_notificaciones(self):

        datos = self.preparar_demo()

        self.assertEqual(
            datos["total_avisos"],
            len(datos["avisos"])
        )

        self.assertGreaterEqual(
            datos["total_avisos"],
            3
        )

        titulos = [
            aviso["titulo"]
            for aviso in datos["avisos"]
        ]

        self.assertIn(
            "Existencias bajas",
            titulos
        )

        self.assertIn(
            "Medida vencida",
            titulos
        )

    def test_riesgos_prioritarios(self):

        datos = self.preparar_demo()

        riesgos = datos["destacados"]

        self.assertLessEqual(len(riesgos), 3)

        for riesgo in riesgos:

            self.assertIn(
                riesgo.nivel,
                ("Alto", "Crítico")
            )

            self.assertNotEqual(
                riesgo.estado,
                "Controlado"
            )

        puntajes = [
            riesgo.puntaje
            for riesgo in riesgos
        ]

        self.assertEqual(
            puntajes,
            sorted(puntajes, reverse=True)
        )

    def test_proximas_inspecciones(self):

        datos = self.preparar_demo()

        self.assertEqual(
            len(datos["proximas"]),
            2
        )

        for inspeccion in datos["proximas"]:

            self.assertGreaterEqual(
                inspeccion.fecha_programada,
                self.hoy
            )

            self.assertIsNone(
                inspeccion.fecha_realizada
            )


if __name__ == "__main__":
    unittest.main()