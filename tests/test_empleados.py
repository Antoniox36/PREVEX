import unittest

from app import create_app

from app.extensions import db

from app.models import Empleado

from app.services.demostracion import cargar

from tests.test_organizacion import ConfigPruebas


class Personal(unittest.TestCase):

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

            e = db.session.scalar(
                db.select(Empleado).where(
                    Empleado.usuario.has()
                )
            )

            self.protegido = e.id

            self.d = dict(

                codigo="TEST99",

                nombres="Ana",

                apellidos="Prueba",

                area_id=e.area_id,

                puesto_id=e.puesto_id
            )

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

    def test_alta(self):

        self.login()

        self.assertEqual(
            self.c.get(
                "/personal/nuevo"
            ).status_code,
            200
        )

        r = self.c.post(
            "/personal/nuevo",
            data=self.d,
            follow_redirects=True
        )

        self.assertIn(
            "Ana Prueba",
            r.text
        )

        self.assertIn(
            "TEST99",
            self.c.get(
                "/personal?q=test99"
            ).text
        )

        self.assertEqual(
            self.c.post(
                "/personal/nuevo",
                data=self.d
            ).status_code,
            200
        )

    def test_supervisor(self):

        self.login(False)

        self.assertEqual(
            self.c.get(
                f"/personal/{self.protegido}"
            ).status_code,
            200
        )

        self.assertEqual(
            self.c.post(
                "/personal/nuevo",
                data=self.d
            ).status_code,
            403
        )

    def test_proteccion(self):

        self.login()

        self.c.post(
            f"/personal/{self.protegido}/estado"
        )

        with self.app.app_context():

            self.assertTrue(
                db.session.get(
                    Empleado,
                    self.protegido
                ).activo
            )

    def test_edicion_estado(self):

        self.login()

        ruta = self.c.post(
            "/personal/nuevo",
            data=self.d
        ).location

        self.d["nombres"] = "Rosa"

        r = self.c.post(
            ruta + "/editar",
            data=self.d,
            follow_redirects=True
        )

        self.assertIn(
            "Rosa Prueba",
            r.text
        )

        for estado in [
            "Inactivo",
            "Activo"
        ]:

            r = self.c.post(
                ruta + "/estado",
                follow_redirects=True
            )

            self.assertIn(
                estado,
                r.text
            )