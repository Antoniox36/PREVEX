import unittest

from io import BytesIO

from datetime import datetime

from openpyxl import load_workbook

from app import create_app

from app.extensions import db

from app.forms.reporte_form import TIPOS

from app.services.demostracion import cargar

from app.services.reporte_excel import excel

from tests.test_organizacion import ConfigPruebas


class Reportes(unittest.TestCase):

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


    def pedir(
        self,
        tipo,
        formato="xlsx",
        **filtros
    ):

        return self.c.post(

            "/reportes",

            data=dict(

                tipo=tipo,

                formato=formato,

                area=0,

                **filtros
            )
        )


    # ==========================================
    # COMPROBAR LAS 16 DESCARGAS
    # ==========================================

    def test_descargas(self):

        for tipo in TIPOS:

            with self.subTest(tipo=tipo):

                p = self.pedir(
                    tipo,
                    "pdf"
                )

                self.assertTrue(

                    p.data.startswith(b"%PDF")
                )

                x = load_workbook(

                    BytesIO(
                        self.pedir(tipo).data
                    )

                ).active

                self.assertEqual(

                    x["A2"].value,

                    TIPOS[tipo]
                )

                self.assertGreater(
                    x.max_row,
                    5
                )

                self.assertNotEqual(

                    x["A6"].value,

                    "Sin registros"
                )

                if tipo == "riesgos":

                    self.assertIsInstance(

                        x["E6"].value,

                        datetime
                    )


    # ==========================================
    # VALIDAR FILTROS
    # ==========================================

    def test_filtros(self):

        r = self.pedir(

            "medidas",

            desde="2026-12-10",

            hasta="2026-12-01"
        )

        self.assertIn(
            b"fecha final",
            r.data
        )


        x = self.pedir(

            "riesgos",

            desde="2099-01-01"
        )

        self.assertEqual(

            load_workbook(

                BytesIO(x.data)

            ).active["A6"].value,

            "Sin registros"
        )


        self.assertEqual(

            self.pedir(
                "personal",
                "exe"

            ).status_code,

            400
        )


    # ==========================================
    # CONTROL DE ACCESO
    # ==========================================

    def test_acceso(self):

        self.assertEqual(

            self.c.get(
                "/reportes"

            ).status_code,

            200
        )

        self.assertIn(

            self.app.test_client().get(

                "/reportes"

            ).status_code,

            (302, 401)
        )


    # ==========================================
    # PROTECCIÓN DE TEXTOS EN EXCEL
    # ==========================================

    def test_texto(self):

        x = excel(

            ["A", "B", "C", "D"],

            ["ID", "Texto"],

            [[1, "=1+1"]]
        )

        self.assertEqual(

            load_workbook(x).active["B6"].data_type,

            "s"
        )