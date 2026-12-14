import re
import unittest

from urllib.parse import urlparse

from app import create_app
from app.extensions import db
from app.models import Usuario

from app.services.demostracion import cargar

from config import Config


class ConfigPruebas(Config):

    TESTING = True

    SECRET_KEY = "clave-exclusiva-para-pruebas"

    SQLALCHEMY_DATABASE_URI = "sqlite:///:memory:"

    WTF_CSRF_ENABLED = True


class PruebasIntegracionAuth(unittest.TestCase):

    def setUp(self):

        self.app = create_app(ConfigPruebas)

        self.client = self.app.test_client()

        # El contexto se utiliza únicamente para
        # preparar la base de datos temporal.

        with self.app.app_context():

            db.create_all()

            cargar(
                "PruebaAdmin123",
                "PruebaSupervisor123"
            )

    def tearDown(self):

        with self.app.app_context():

            db.session.remove()
            db.engine.dispose()

    # ==========================================
    # FUNCIONES AUXILIARES
    # ==========================================

    def obtener_csrf(self, ruta="/login"):

        respuesta = self.client.get(ruta)

        self.assertEqual(
            respuesta.status_code,
            200
        )

        contenido = respuesta.get_data(as_text=True)

        resultado = re.search(
            r'name="csrf_token"[^>]*value="([^"]+)"',
            contenido
        )

        self.assertIsNotNone(
            resultado,
            "No se encontró el token CSRF."
        )

        return resultado.group(1)

    def iniciar_sesion(self, usuario, password):

        token = self.obtener_csrf()

        return self.client.post(
            "/login",
            data={
                "username": usuario,
                "password": password,
                "csrf_token": token
            },
            follow_redirects=True
        )

    # ==========================================
    # PRUEBA DE PÁGINA DE LOGIN
    # ==========================================

    def test_pagina_login(self):

        respuesta = self.client.get("/login")

        self.assertEqual(
            respuesta.status_code,
            200
        )

        self.assertIn(
            "Iniciar sesión",
            respuesta.get_data(as_text=True)
        )

    # ==========================================
    # PROTECCIÓN DEL DASHBOARD
    # ==========================================

    def test_dashboard_sin_autenticacion(self):

        respuesta = self.client.get("/dashboard")

        self.assertEqual(
            respuesta.status_code,
            302
        )

        self.assertEqual(
            urlparse(respuesta.location).path,
            "/login"
        )

    # ==========================================
    # LOGIN ADMINISTRADOR
    # ==========================================

    def test_login_administrador(self):

        respuesta = self.iniciar_sesion(
            "admin",
            "PruebaAdmin123"
        )

        self.assertEqual(
            respuesta.status_code,
            200
        )

        self.assertEqual(
            respuesta.request.path,
            "/dashboard"
        )

        self.assertIn(
            "Elena Reyes",
            respuesta.get_data(as_text=True)
        )

    # ==========================================
    # LOGIN SUPERVISOR
    # ==========================================

    def test_login_supervisor(self):

        respuesta = self.iniciar_sesion(
            "supervisor",
            "PruebaSupervisor123"
        )

        self.assertEqual(
            respuesta.status_code,
            200
        )

        self.assertEqual(
            respuesta.request.path,
            "/dashboard"
        )

        self.assertIn(
            "Marco Luna",
            respuesta.get_data(as_text=True)
        )

    # ==========================================
    # CREDENCIALES INCORRECTAS
    # ==========================================

    def test_login_incorrecto(self):

        respuesta = self.iniciar_sesion(
            "admin",
            "PasswordIncorrecto"
        )

        self.assertIn(
            "Usuario o contraseña incorrectos.",
            respuesta.get_data(as_text=True)
        )

        with self.client.session_transaction() as sesion:

            self.assertNotIn("_user_id", sesion)

    # ==========================================
    # PROTECCIÓN CSRF
    # ==========================================

    def test_login_sin_csrf(self):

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

        self.assertEqual(
            urlparse(respuesta.location).path,
            "/login"
        )

        with self.client.session_transaction() as sesion:

            self.assertNotIn("_user_id", sesion)

    # ==========================================
    # CIERRE DE SESIÓN
    # ==========================================

    def test_cierre_sesion(self):

        # Iniciar sesión

        respuesta_login = self.iniciar_sesion(
            "admin",
            "PruebaAdmin123"
        )

        self.assertEqual(
            respuesta_login.request.path,
            "/dashboard"
        )

        # Comprobar que existe una sesión activa

        with self.client.session_transaction() as sesion:

            self.assertIn("_user_id", sesion)

        # Obtener el token de la sesión actual

        token = self.obtener_csrf("/dashboard")

        # Solicitar cierre de sesión

        respuesta = self.client.post(
            "/logout",
            data={
                "csrf_token": token
            },
            follow_redirects=False
        )

        # Comprobar redirección al login

        self.assertEqual(
            respuesta.status_code,
            302
        )

        self.assertEqual(
            urlparse(respuesta.location).path,
            "/login"
        )

        # Comprobar eliminación de la sesión

        with self.client.session_transaction() as sesion:

            self.assertNotIn("_user_id", sesion)

        # Verificar que el Dashboard vuelve
        # a estar protegido

        respuesta_dashboard = self.client.get(
            "/dashboard"
        )

        self.assertEqual(
            respuesta_dashboard.status_code,
            302
        )

        self.assertEqual(
            urlparse(respuesta_dashboard.location).path,
            "/login"
        )

    # ==========================================
    # PERSISTENCIA DE SESIÓN
    # ==========================================

    def test_persistencia_sesion(self):

        self.iniciar_sesion(
            "admin",
            "PruebaAdmin123"
        )

        respuesta = self.client.get("/dashboard")

        self.assertEqual(
            respuesta.status_code,
            200
        )

    # ==========================================
    # REGISTRO DEL ÚLTIMO ACCESO
    # ==========================================

    def test_actualizacion_ultimo_acceso(self):

        self.iniciar_sesion(
            "admin",
            "PruebaAdmin123"
        )

        with self.app.app_context():

            usuario = db.session.scalar(
                db.select(Usuario).filter_by(
                    username="admin"
                )
            )

            self.assertIsNotNone(usuario)

            self.assertIsNotNone(
                usuario.ultimo_acceso
            )


if __name__ == "__main__":

    unittest.main()