import unittest

from datetime import date, timedelta

from app import create_app

from app.extensions import db

from app.models import (
    Riesgo,
    Area,
    CategoriaRiesgo
)

from app.services.demostracion import cargar

from app.services.riesgo_service import (
    consultar_riesgos,
    obtener_estadisticas
)

from app.services.dashboard_service import panel

from config import Config


class ConfigPruebas(Config):

    TESTING = True

    SECRET_KEY = "clave-exclusiva-para-pruebas"

    SQLALCHEMY_DATABASE_URI = "sqlite:///:memory:"

    WTF_CSRF_ENABLED = False


class PruebasRiesgos(unittest.TestCase):

    def setUp(self):

        self.app = create_app(ConfigPruebas)

        self.client = self.app.test_client()

        with self.app.app_context():

            db.create_all()

            cargar(
                "PruebaAdmin123",
                "PruebaSupervisor123"
            )

            self.area_id = db.session.scalar(
                db.select(Area.id)
                .where(Area.activo.is_(True))
            )

            self.categoria_id = db.session.scalar(
                db.select(CategoriaRiesgo.id)
            )

    def tearDown(self):

        with self.app.app_context():

            db.session.remove()

            db.drop_all()

            db.engine.dispose()

    def iniciar_sesion(self):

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

    def datos_validos(self):

        return {
            "descripcion": "Riesgo de prueba automatizada",
            "area_id": self.area_id,
            "categoria_id": self.categoria_id,
            "fecha_identificacion": date.today().isoformat(),
            "probabilidad": 4,
            "severidad": 5,
            "estado": "Abierto"
        }

    def test_acceso_protegido(self):

        respuesta = self.client.get("/riesgos")

        self.assertEqual(
            respuesta.status_code,
            302
        )

    def test_listado(self):

        self.iniciar_sesion()

        respuesta = self.client.get("/riesgos")

        self.assertEqual(
            respuesta.status_code,
            200
        )

        with self.app.app_context():

            self.assertEqual(
                len(consultar_riesgos()),
                6
            )

    def test_formulario(self):

        self.iniciar_sesion()

        respuesta = self.client.get("/riesgos/nuevo")

        self.assertEqual(
            respuesta.status_code,
            200
        )

        self.assertIn(
            "Matriz de riesgos",
            respuesta.get_data(as_text=True)
        )

    def test_registro(self):

        self.iniciar_sesion()

        respuesta = self.client.post(
            "/riesgos/nuevo",
            data=self.datos_validos()
        )

        self.assertEqual(
            respuesta.status_code,
            302
        )

        with self.app.app_context():

            self.assertEqual(
                len(consultar_riesgos()),
                7
            )

    def test_clasificacion_automatica(self):

        self.iniciar_sesion()

        self.client.post(
            "/riesgos/nuevo",
            data=self.datos_validos()
        )

        with self.app.app_context():

            riesgo = db.session.scalar(
                db.select(Riesgo)
                .where(
                    Riesgo.descripcion ==
                    "Riesgo de prueba automatizada"
                )
            )

            self.assertIsNotNone(riesgo)

            self.assertEqual(riesgo.puntaje, 20)

            self.assertEqual(riesgo.nivel, "Crítico")

    def test_fecha_futura(self):

        self.iniciar_sesion()

        datos = self.datos_validos()

        datos["fecha_identificacion"] = (
            date.today() + timedelta(days=1)
        ).isoformat()

        respuesta = self.client.post(
            "/riesgos/nuevo",
            data=datos
        )

        self.assertEqual(
            respuesta.status_code,
            200
        )

        with self.app.app_context():

            self.assertEqual(
                len(consultar_riesgos()),
                6
            )

    def test_probabilidad_invalida(self):

        self.iniciar_sesion()

        datos = self.datos_validos()

        datos["probabilidad"] = 8

        self.client.post(
            "/riesgos/nuevo",
            data=datos
        )

        with self.app.app_context():

            self.assertEqual(
                len(consultar_riesgos()),
                6
            )

    def test_edicion(self):

        self.iniciar_sesion()

        with self.app.app_context():

            riesgo_id = db.session.scalar(
                db.select(Riesgo.id)
            )

        datos = self.datos_validos()

        datos["estado"] = "Controlado"

        respuesta = self.client.post(
            f"/riesgos/{riesgo_id}/editar",
            data=datos
        )

        self.assertEqual(
            respuesta.status_code,
            302
        )

        with self.app.app_context():

            riesgo = db.session.get(
                Riesgo,
                riesgo_id
            )

            self.assertEqual(
                riesgo.estado,
                "Controlado"
            )

            self.assertEqual(
                len(consultar_riesgos()),
                6
            )

    def test_busqueda(self):

        with self.app.app_context():

            resultados = consultar_riesgos(
                busqueda="pasillo"
            )

            self.assertGreaterEqual(
                len(resultados),
                1
            )

    def test_filtro_nivel(self):

        with self.app.app_context():

            resultados = consultar_riesgos(
                nivel="Crítico"
            )

            self.assertGreaterEqual(
                len(resultados),
                1
            )

            for riesgo in resultados:

                self.assertEqual(
                    riesgo.nivel,
                    "Crítico"
                )

    def test_estadisticas(self):

        with self.app.app_context():

            resultados = obtener_estadisticas(
                consultar_riesgos()
            )

            self.assertEqual(
                resultados["total"],
                6
            )

    def test_actualizacion_dashboard(self):

        self.iniciar_sesion()

        self.client.post(
            "/riesgos/nuevo",
            data=self.datos_validos()
        )

        with self.app.app_context():

            datos = panel()

            self.assertEqual(
                datos["riesgos_registrados"],
                7
            )


if __name__ == "__main__":
    unittest.main()