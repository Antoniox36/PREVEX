import unittest

from app import create_app

from app.extensions import db

from app.models import (
    Area,
    Puesto,
    Empleado
)

from app.services.demostracion import cargar

from app.services.organizacion_service import (
    consultar_registros,
    calcular_estadisticas
)

from config import Config


class ConfigPruebas(Config):

    TESTING = True

    SECRET_KEY = "clave-exclusiva-para-pruebas"

    SQLALCHEMY_DATABASE_URI = "sqlite:///:memory:"

    WTF_CSRF_ENABLED = False


class PruebasOrganizacion(unittest.TestCase):

    def setUp(self):

        self.app = create_app(ConfigPruebas)

        self.client = self.app.test_client()

        with self.app.app_context():

            db.create_all()

            cargar(
                "PruebaAdmin123",
                "PruebaSupervisor123"
            )

    def tearDown(self):

        with self.app.app_context():

            db.session.remove()

            db.drop_all()

            db.engine.dispose()

    def login_admin(self):

        respuesta = self.client.post(
            "/login",
            data={
                "username": "admin",
                "password": "PruebaAdmin123"
            }
        )

        self.assertEqual(
            respuesta.status_code,
            302
        )

    def login_supervisor(self):

        respuesta = self.client.post(
            "/login",
            data={
                "username": "supervisor",
                "password": "PruebaSupervisor123"
            }
        )

        self.assertEqual(
            respuesta.status_code,
            302
        )

    def crear_area(self):

        return self.client.post(
            "/organizacion/areas/nuevo",
            data={
                "nombre": "Área de prueba",
                "descripcion": "Descripción de prueba",
                "ubicacion": "Zona norte"
            }
        )

    def test_acceso_protegido(self):

        respuesta = self.client.get(
            "/organizacion/areas"
        )

        self.assertEqual(
            respuesta.status_code,
            302
        )

    def test_listado_areas(self):

        self.login_admin()

        respuesta = self.client.get(
            "/organizacion/areas"
        )

        self.assertEqual(
            respuesta.status_code,
            200
        )

    def test_listado_puestos(self):

        self.login_admin()

        respuesta = self.client.get(
            "/organizacion/puestos"
        )

        self.assertEqual(
            respuesta.status_code,
            200
        )

    def test_registro_area(self):

        self.login_admin()

        respuesta = self.crear_area()

        self.assertEqual(
            respuesta.status_code,
            302
        )

        with self.app.app_context():

            area = db.session.scalar(
                db.select(Area).where(
                    Area.nombre == "Área de prueba"
                )
            )

            self.assertIsNotNone(area)

            self.assertTrue(area.activo)

    def test_registro_puesto(self):

        self.login_admin()

        respuesta = self.client.post(
            "/organizacion/puestos/nuevo",
            data={
                "nombre": "Auxiliar de prueba",
                "descripcion": "Puesto temporal"
            }
        )

        self.assertEqual(
            respuesta.status_code,
            302
        )

        with self.app.app_context():

            puesto = db.session.scalar(
                db.select(Puesto).where(
                    Puesto.nombre == "Auxiliar de prueba"
                )
            )

            self.assertIsNotNone(puesto)

    def test_nombre_duplicado(self):

        self.login_admin()

        self.crear_area()

        respuesta = self.crear_area()

        self.assertEqual(
            respuesta.status_code,
            200
        )

        self.assertIn(
            "Ya existe",
            respuesta.get_data(as_text=True)
        )

    def test_edicion(self):

        self.login_admin()

        self.crear_area()

        with self.app.app_context():

            area_id = db.session.scalar(
                db.select(Area.id).where(
                    Area.nombre == "Área de prueba"
                )
            )

        respuesta = self.client.post(
            f"/organizacion/areas/{area_id}/editar",
            data={
                "nombre": "Área modificada",
                "descripcion": "Modificación",
                "ubicacion": "Nueva ubicación"
            }
        )

        self.assertEqual(
            respuesta.status_code,
            302
        )

        with self.app.app_context():

            area = db.session.get(
                Area,
                area_id
            )

            self.assertEqual(
                area.nombre,
                "Área modificada"
            )

    def test_desactivar_area_ocupada(self):

        self.login_admin()

        with self.app.app_context():

            area_id = db.session.scalar(
                db.select(Empleado.area_id)
                .where(
                    Empleado.activo.is_(True)
                )
            )

        self.client.post(
            f"/organizacion/areas/{area_id}/estado"
        )

        with self.app.app_context():

            area = db.session.get(
                Area,
                area_id
            )

            self.assertTrue(area.activo)

    def test_activar_desactivar(self):

        self.login_admin()

        self.crear_area()

        with self.app.app_context():

            area_id = db.session.scalar(
                db.select(Area.id).where(
                    Area.nombre == "Área de prueba"
                )
            )

        ruta = (
            f"/organizacion/areas/{area_id}/estado"
        )

        self.client.post(ruta)

        with self.app.app_context():

            area = db.session.get(
                Area,
                area_id
            )

            self.assertFalse(area.activo)

        self.client.post(ruta)

        with self.app.app_context():

            area = db.session.get(
                Area,
                area_id
            )

            self.assertTrue(area.activo)

    def test_consulta_supervisor(self):

        self.login_supervisor()

        respuesta = self.client.get(
            "/organizacion/areas"
        )

        self.assertEqual(
            respuesta.status_code,
            200
        )

    def test_restriccion_supervisor(self):

        self.login_supervisor()

        respuesta = self.crear_area()

        self.assertEqual(
            respuesta.status_code,
            403
        )

    def test_estadisticas(self):

        with self.app.app_context():

            registros = consultar_registros(
                "areas"
            )

            datos = calcular_estadisticas(
                registros
            )

            self.assertEqual(
                datos["empleados"],
                15
            )


if __name__ == "__main__":
    unittest.main()