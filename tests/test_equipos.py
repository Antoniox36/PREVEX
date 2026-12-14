import unittest

from datetime import date, timedelta

from app import create_app

from app.extensions import db

from app.models import (
    Equipo,
    Empleado
)

from app.services.demostracion import cargar

from app.services.dashboard_service import panel

from tests.test_organizacion import ConfigPruebas


class Equipos(unittest.TestCase):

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

            self.id = db.session.scalar(

                db.select(
                    Empleado.id
                ).where(
                    Empleado.activo.is_(True)
                )
            )

        self.d = dict(

            codigo="E99",

            nombre="Equipo temporal",

            entrada=3,

            stock_minimo=2
        )

        self.p = dict(

            empleado_id=self.id,

            cantidad=2,

            fecha_entrega=date.today().isoformat(),

            fecha_renovacion=(
                date.today() + timedelta(days=5)
            ).isoformat()
        )

    def alta(self):

        self.c.post(
            "/login",

            data=dict(

                username="admin",

                password="PruebaAdmin123"
            )
        )

        self.assertEqual(

            self.c.get(
                "/equipos/nuevo"
            ).status_code,

            200
        )

        return self.c.post(
            "/equipos/nuevo",
            data=self.d
        ).location

    def test_entrega(self):

        ruta = self.alta()

        self.assertEqual(

            self.c.get(
                ruta + "/entrega"
            ).status_code,

            200
        )

        r = self.c.post(
            ruta + "/entrega",

            data=self.p,

            follow_redirects=True
        )

        self.assertIn(
            "Próxima",
            r.text
        )

        self.assertIn(

            "Equipo temporal",

            self.c.get(
                f"/personal/{self.id}"
            ).text
        )

        self.assertIn(

            "Equipo temporal",

            self.c.get(
                "/equipos?bajo=1"
            ).text
        )

        with self.app.app_context():

            self.assertEqual(

                panel()["equipos_bajo_minimo"],

                2
            )

    def test_rechazos(self):

        ruta = self.alta()

        for cambio in [

            dict(cantidad=4),

            dict(cantidad=0),

            dict(empleado_id=0),

            dict(
                fecha_renovacion=self.p["fecha_entrega"]
            )

        ]:

            self.assertEqual(

                self.c.post(

                    ruta + "/entrega",

                    data=self.p | cambio

                ).status_code,

                200
            )

        with self.app.app_context():

            self.assertEqual(

                Equipo.query.filter_by(
                    codigo="E99"
                ).one().disponible,

                3
            )

    def test_reabastecer(self):

        ruta = self.alta()

        self.c.post(

            ruta + "/editar",

            data=self.d | dict(
                entrada=2
            )
        )

        with self.app.app_context():

            self.assertEqual(

                Equipo.query.filter_by(
                    codigo="E99"
                ).one().disponible,

                5
            )

    def test_permisos(self):

        self.assertEqual(

            self.c.get(
                "/equipos"
            ).status_code,

            302
        )

        self.c.post(
            "/login",

            data=dict(

                username="supervisor",

                password="PruebaSupervisor123"
            )
        )

        self.assertEqual(

            self.c.get(
                "/equipos"
            ).status_code,

            200
        )

        self.assertEqual(

            self.c.post(
                "/equipos/nuevo",
                data=self.d
            ).status_code,

            403
        )