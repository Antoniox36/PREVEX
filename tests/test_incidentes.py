import unittest

from app import create_app

from app.extensions import db

from app.models import (
    Empleado,
    Incidente,
    Riesgo
)

from app.services.demostracion import cargar

from app.services.dashboard_service import panel

from tests.test_organizacion import ConfigPruebas


class Eventos(unittest.TestCase):

    def setUp(self):

        self.app = create_app(
            ConfigPruebas
        )

        self.c = self.app.test_client()

        with self.app.app_context():

            db.create_all()

            cargar(
                "PruebaAdmin123",
                "PruebaSupervisor123"
            )

            self.a, self.b = db.session.scalars(
                db.select(
                    Empleado.id
                ).limit(2)
            ).all()

            r = db.session.scalar(
                db.select(Riesgo)
            )

            self.d = dict(

                tipo="Incidente",

                fecha_hora="2026-01-01T09:30",

                descripcion="Evento de integración",

                area_id=r.area_id,

                riesgo_id=r.id
            )

            self.d[
                f"rol_{self.a}"
            ] = "Informante"

            self.d[
                f"rol_{self.b}"
            ] = "Testigo"

    def login(self, admin=True):

        self.c.post(
            "/login",

            data=dict(

                username=(
                    "admin"
                    if admin
                    else "supervisor"
                ),

                password=(
                    "PruebaAdmin123"
                    if admin
                    else "PruebaSupervisor123"
                )
            )
        )

    def test_flujo(self):

        self.login()

        for ruta in [
            "/incidentes",
            "/incidentes/nuevo"
        ]:

            self.assertEqual(
                self.c.get(
                    ruta
                ).status_code,
                200
            )

        ruta = self.c.post(
            "/incidentes/nuevo",
            data=self.d
        ).location

        self.assertIn(
            "Testigo",
            self.c.get(ruta).text
        )

        for id in (
            self.a,
            self.b
        ):

            self.assertIn(
                self.d["descripcion"],

                self.c.get(
                    f"/personal/{id}"
                ).text
            )

        self.assertEqual(
            self.c.get(
                ruta + "/editar"
            ).status_code,
            200
        )

        self.d[
            f"rol_{self.a}"
        ] = "Afectado"

        self.d[
            f"rol_{self.b}"
        ] = ""

        self.c.post(
            ruta + "/editar",
            data=self.d
        )

        self.assertIn(
            "Afectado",
            self.c.get(ruta).text
        )

        self.assertNotIn(
            self.d["descripcion"],

            self.c.get(
                f"/personal/{self.b}"
            ).text
        )

        with self.app.app_context():

            self.assertEqual(
                panel()["eventos_registrados"],
                4
            )

    def test_validaciones(self):

        self.login()

        for cambio in [

            {
                "fecha_hora": "2099-01-01T09:30"
            },

            {
                f"rol_{self.a}": "Otro"
            },

            {
                f"rol_{self.a}": "",
                f"rol_{self.b}": ""
            },

            {
                "area_id": 99999
            }

        ]:

            r = self.c.post(
                "/incidentes/nuevo",
                data=self.d | cambio
            )

            self.assertEqual(
                r.status_code,
                200
            )

        with self.app.app_context():

            self.assertEqual(
                panel()["eventos_registrados"],
                3
            )

    def test_permisos(self):

        self.assertEqual(
            self.c.get(
                "/incidentes"
            ).status_code,
            302
        )

        self.login(False)

        ruta = self.c.post(
            "/incidentes/nuevo",
            data=self.d
        ).location

        self.assertEqual(
            self.c.post(
                ruta + "/editar",
                data=self.d
            ).status_code,
            403
        )