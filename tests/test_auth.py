import unittest

from flask import Flask

from sqlalchemy import text

from app.extensions import db

from app.models import (
    Rol,
    Usuario
)

from app.services.auth_service import AuthService


class PruebasAutenticacion(unittest.TestCase):

    def setUp(self):

        self.app = Flask(__name__)

        self.app.config.update(
            TESTING=True,
            SECRET_KEY="clave-temporal-de-pruebas",
            SQLALCHEMY_DATABASE_URI="sqlite:///:memory:",
            SQLALCHEMY_TRACK_MODIFICATIONS=False
        )

        db.init_app(self.app)

        contexto = self.app.app_context()

        contexto.push()

        self.addCleanup(contexto.pop)

        db.session.execute(
            text("PRAGMA foreign_keys=ON")
        )

        db.create_all()

        self.rol = Rol(
            nombre="Administrador",
            activo=True
        )

        self.usuario = Usuario(
            username="usuario_prueba",
            rol=self.rol,
            activo=True
        )

        self.usuario.establecer_password(
            "ClaveTemporal123"
        )

        db.session.add(self.usuario)
        db.session.commit()

    def test_credenciales_correctas(self):

        usuario = AuthService.autenticar(
            "usuario_prueba",
            "ClaveTemporal123"
        )

        self.assertIsNotNone(usuario)

        self.assertEqual(
            usuario.username,
            "usuario_prueba"
        )

    def test_password_incorrecto(self):

        usuario = AuthService.autenticar(
            "usuario_prueba",
            "Incorrecta123"
        )

        self.assertIsNone(usuario)

    def test_usuario_inexistente(self):

        usuario = AuthService.autenticar(
            "inexistente",
            "ClaveTemporal123"
        )

        self.assertIsNone(usuario)

    def test_usuario_inactivo(self):

        self.usuario.activo = False

        db.session.commit()

        usuario = AuthService.autenticar(
            "usuario_prueba",
            "ClaveTemporal123"
        )

        self.assertIsNone(usuario)

    def test_rol_inactivo(self):

        self.rol.activo = False

        db.session.commit()

        usuario = AuthService.autenticar(
            "usuario_prueba",
            "ClaveTemporal123"
        )

        self.assertIsNone(usuario)

    def test_campos_vacios(self):

        usuario = AuthService.autenticar(
            "",
            ""
        )

        self.assertIsNone(usuario)

    def test_password_almacenado_como_hash(self):

        self.assertNotEqual(
            self.usuario.password_hash,
            "ClaveTemporal123"
        )

        self.assertTrue(
            self.usuario.verificar_password(
                "ClaveTemporal123"
            )
        )

    def test_registro_ultimo_acceso(self):

        self.assertIsNone(
            self.usuario.ultimo_acceso
        )

        AuthService.registrar_acceso(
            self.usuario
        )

        self.assertIsNotNone(
            self.usuario.ultimo_acceso
        )

    def test_identificacion_administrador(self):

        self.assertTrue(
            self.usuario.es_administrador
        )

        self.assertFalse(
            self.usuario.es_supervisor
        )


if __name__ == "__main__":

    unittest.main()