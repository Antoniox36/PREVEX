import unittest

from datetime import date, timedelta

from app import create_app

from app.extensions import db

from app.models import (
    Hallazgo,
    MedidaCorrectiva as M
)

from app.services.demostracion import cargar

from tests.test_organizacion import ConfigPruebas


class Seguimiento(unittest.TestCase):

    def setUp(self):

        self.app = create_app(
            ConfigPruebas
        )

        with self.app.app_context():

            db.create_all()

            cargar(
                "PruebaAdmin123",
                "PruebaSupervisor123"
            )

        self.c = self.app.test_client()

        self.c.post(

            "/login",

            data=dict(
                username="admin",
                password="PruebaAdmin123"
            )
        )

        self.hoy = date.today().isoformat()


    def crear(self, ruta, **datos):

        r = self.c.post(
            ruta,
            data=datos
        )

        self.assertEqual(
            r.status_code,
            302
        )

        self.assertEqual(

            self.c.get(r.location).status_code,

            200
        )

        return r.location


    def test_ciclo(self):

        i = self.crear(

            "/inspecciones/nueva",

            area=1,

            persona=2,

            fecha=self.hoy
        )

        self.assertEqual(

            self.c.get(
                i + "/hallazgo"
            ).status_code,

            409
        )

        self.crear(

            i + "/realizar",

            fecha=self.hoy,

            notas="Área revisada"
        )

        self.crear(

            i + "/hallazgo",

            riesgo=0,

            notas="Piso húmedo"
        )

        with self.app.app_context():

            h = db.session.scalar(

                db.select(
                    Hallazgo.id

                ).order_by(
                    Hallazgo.id.desc()
                )
            )

        m = self.crear(

            "/medidas/nueva",

            origen=f"hallazgo:{h}",

            persona=2,

            fecha=self.hoy,

            notas="Revisar drenaje"
        )

        self.assertEqual(

            self.c.post(
                m + "/cerrar"
            ).status_code,

            409
        )

        self.crear(

            m + "/solucion",

            notas="Drenaje revisado"
        )

        self.crear(
            m + "/cerrar"
        )

        self.assertEqual(

            self.c.post(
                m + "/cerrar"
            ).status_code,

            409
        )

        with self.app.app_context():

            x = db.session.get(

                M,

                int(m.split("/")[-1])
            )

            self.assertEqual(

                (
                    x.estado,
                    x.hallazgo_id
                ),

                (
                    "Cerrada",
                    h
                )
            )

            self.assertTrue(
                x.verificador_id
            )


    def test_listas(self):

        rutas = [

            "/inspecciones",

            "/medidas",

            "/medidas/nueva",

            "/inspecciones/nueva"
        ]

        for ruta in rutas:

            self.assertEqual(

                self.c.get(ruta).status_code,

                200
            )


    def test_plazo_y_origen(self):

        ayer = (

            date.today() - timedelta(days=1)

        ).isoformat()

        casos = [

            ("riesgo:1", ayer),

            ("riesgo:99999", self.hoy)
        ]

        for origen, fecha in casos:

            r = self.c.post(

                "/medidas/nueva",

                data=dict(

                    origen=origen,

                    fecha=fecha,

                    persona=2,

                    notas="Prueba"
                )
            )

            self.assertEqual(
                r.status_code,
                200
            )

        for tipo in [
            "riesgo",
            "incidente"
        ]:

            self.crear(

                "/medidas/nueva",

                origen=tipo + ":1",

                fecha=self.hoy,

                persona=2,

                notas="Prueba"
            )


    def test_supervisor(self):

        c = self.app.test_client()

        c.post(

            "/login",

            data=dict(

                username="supervisor",

                password="PruebaSupervisor123"
            )
        )

        with self.app.app_context():

            m = "/medidas/" + str(

                db.session.scalar(

                    db.select(M.id).where(

                        M.fecha_ejecucion.is_(None)
                    )
                )
            )

        self.assertEqual(

            c.post(

                m + "/solucion",

                data={
                    "notas": "Resuelto"
                }

            ).status_code,

            302
        )

        self.assertEqual(

            c.post(
                m + "/cerrar"
            ).status_code,

            403
        )