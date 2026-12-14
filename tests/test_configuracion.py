import sqlite3
import unittest

from app import create_app

from app.extensions import db

from app.models import (
    Usuario,
    Rol,
    Empleado,
    Empresa
)

from app.services.demostracion import cargar

from tests.test_organizacion import ConfigPruebas


BASE = "/configuracion"

ADMIN = "PruebaAdmin123"

NUEVA = "EjemploNuevo456"


class Configuracion(unittest.TestCase):

    def setUp(self):

        self.app = create_app(
            ConfigPruebas
        )

        with self.app.app_context():

            db.create_all()

            cargar(
                ADMIN,
                "PruebaSupervisor123"
            )

            self.id = db.session.scalar(

                db.select(Usuario.id).filter_by(
                    username="admin"
                )
            )

            self.rol = db.session.scalar(

                db.select(Rol.id).filter_by(
                    nombre="Supervisor"
                )
            )

            self.emp = db.session.scalar(

                db.select(Empleado.id).where(
                    ~Empleado.usuario.has()
                )
            )

        self.c = self.login(
            "admin",
            ADMIN
        )


    def login(self, nombre, clave):

        c = self.app.test_client()

        c.post(

            "/login",

            data=dict(
                username=nombre,
                password=clave
            )
        )

        return c


    # ==========================================
    # PERMISOS
    # ==========================================

    def test_permisos(self):

        s = self.login(
            "supervisor",
            "PruebaSupervisor123"
        )

        self.assertEqual(
            s.get(BASE).status_code,
            403
        )

        self.assertEqual(

            s.post(
                BASE + "/respaldo"
            ).status_code,

            403
        )

        self.assertEqual(

            self.c.post(

                f"{BASE}/usuarios/{self.id}",

                data=dict(
                    actual=ADMIN,
                    rol_id=self.rol
                )

            ).status_code,

            403
        )


    # ==========================================
    # VISTAS
    # ==========================================

    def test_vistas(self):

        for ruta in [

            "",

            "/empresa",

            "/usuarios/nuevo",

            f"/usuarios/{self.id}/clave"

        ]:

            self.assertEqual(

                self.c.get(
                    BASE + ruta
                ).status_code,

                200
            )


    # ==========================================
    # EMPRESA
    # ==========================================

    def test_empresa(self):

        self.c.post(

            BASE + "/empresa",

            data=dict(

                nombre="Bethel",

                actividad_economica="Tienda"
            )
        )

        with self.app.app_context():

            self.assertEqual(

                db.session.get(
                    Empresa,
                    1
                ).nombre,

                "Bethel"
            )


    # ==========================================
    # CUENTAS
    # ==========================================

    def test_cuenta(self):

        datos = dict(

            username="prueba",

            empleado_id=self.emp,

            rol_id=self.rol,

            actual=ADMIN,

            nueva=NUEVA,

            repetir=NUEVA
        )

        ruta = BASE + "/usuarios/nuevo"

        self.assertEqual(

            self.c.post(
                ruta,
                data=datos
            ).status_code,

            302
        )

        self.assertEqual(

            self.c.post(
                ruta,
                data=datos
            ).status_code,

            200
        )

        with self.app.app_context():

            u = db.session.scalar(

                db.select(Usuario).filter_by(
                    username="prueba"
                )
            )

            self.assertTrue(
                u.verificar_password(NUEVA)
            )

            editar = f"{BASE}/usuarios/{u.id}"


        s = self.login(
            "prueba",
            NUEVA
        )

        self.assertEqual(
            s.get("/dashboard").status_code,
            200
        )

        self.assertEqual(
            self.c.get(editar).status_code,
            200
        )

        self.c.post(

            editar,

            data=dict(
                rol_id=self.rol,
                actual=ADMIN
            )
        )

        self.assertEqual(
            s.get("/dashboard").status_code,
            302
        )


    # ==========================================
    # CONTRASEÑA PROPIA
    # ==========================================

    def test_clave(self):

        otra = self.login(
            "admin",
            ADMIN
        )

        ruta = f"{BASE}/usuarios/{self.id}/clave"

        datos = dict(

            actual="incorrecta",

            nueva=NUEVA,

            repetir=NUEVA
        )

        self.assertEqual(

            self.c.post(
                ruta,
                data=datos
            ).status_code,

            200
        )

        datos["actual"] = ADMIN

        self.c.post(
            ruta,
            data=datos
        )

        self.assertEqual(
            otra.get(BASE).status_code,
            302
        )

        self.assertEqual(

            self.login(
                "admin",
                NUEVA
            ).get(BASE).status_code,

            200
        )


    # ==========================================
    # RESPALDOS
    # ==========================================

    def test_respaldo(self):

        ruta = BASE + "/respaldo"

        self.assertEqual(

            self.c.post(

                ruta,

                data={"actual": "mal"}

            ).status_code,

            302
        )

        r = self.c.post(

            ruta,

            data={"actual": ADMIN}
        )

        self.assertTrue(
            r.data.startswith(b"SQLite format 3")
        )

        con = sqlite3.connect(
            ":memory:"
        )

        self.addCleanup(
            con.close
        )

        con.deserialize(
            r.data
        )

        self.assertEqual(

            con.execute(

                "PRAGMA integrity_check"

            ).fetchone(),

            ("ok",)
        )

        self.assertGreater(

            con.execute(

                "SELECT count(*) FROM usuarios"

            ).fetchone()[0],

            0
        )


    # ==========================================
    # ROLES Y RESTABLECIMIENTO
    # ==========================================

    def test_rol_y_restablecimiento(self):

        with self.app.app_context():

            uid = db.session.scalar(

                db.select(Usuario.id).filter_by(
                    username="supervisor"
                )
            )

            rol = db.session.get(
                Usuario,
                self.id
            ).rol_id


        ruta = f"{BASE}/usuarios/{uid}"

        s = self.login(

            "supervisor",

            "PruebaSupervisor123"
        )

        self.c.post(

            ruta,

            data=dict(

                actual=ADMIN,

                rol_id=rol,

                activo="y"
            )
        )

        self.assertEqual(
            s.get(BASE).status_code,
            302
        )

        self.assertEqual(

            self.login(

                "supervisor",

                "PruebaSupervisor123"

            ).get(BASE).status_code,

            200
        )

        self.c.post(

            ruta + "/clave",

            data=dict(

                actual=ADMIN,

                nueva=NUEVA,

                repetir=NUEVA
            )
        )

        self.assertEqual(

            self.login(

                "supervisor",

                NUEVA

            ).get(BASE).status_code,

            200
        )