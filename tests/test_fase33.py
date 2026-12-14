import unittest
from datetime import date
from flask import Flask
from sqlalchemy.exc import IntegrityError
from app.extensions import db
from app.models import Empresa, Area, Puesto, Empleado, Equipo, Riesgo, CategoriaRiesgo
from app.services.inventario import registrar_entrega


class Pruebas(unittest.TestCase):
    def setUp(self):
        app = Flask(__name__)
        app.config["SQLALCHEMY_DATABASE_URI"] = "sqlite:///:memory:"
        db.init_app(app)
        ctx = app.app_context()
        ctx.push()
        self.addCleanup(ctx.pop)
        db.create_all()
        empresa = Empresa(id=1, nombre="Demo", actividad_economica="Tienda")
        area = Area(id=1, empresa=empresa, nombre="Caja")
        puesto = Puesto(empresa=empresa, nombre="Cajero")
        db.session.add_all([
            Empleado(id=1, codigo="E1", nombres="Ana", apellidos="Demo", area=area, puesto=puesto),
            Equipo(id=1, nombre="Guantes", codigo="G1", unidades_ingresadas=3),
            CategoriaRiesgo(id=1, nombre="Demo")
        ])
        db.session.commit()

    def test_niveles(self):
        for p,s,n in [(2,2,"Bajo"),(3,3,"Moderado"),(3,5,"Alto"),(4,4,"Crítico")]:
            self.assertEqual(Riesgo(probabilidad=p, severidad=s).nivel, n)

    def test_limites(self):
        db.session.add(Riesgo(probabilidad=6, severidad=2, descripcion="Demo",
                              area_id=1, categoria_id=1, fecha_identificacion=date.today()))
        with self.assertRaises(IntegrityError):
            db.session.flush()
        db.session.rollback()

    def test_existencias(self):
        registrar_entrega(1,1,2,date.today())
        db.session.commit()
        with self.assertRaisesRegex(ValueError, "Existencias"):
            registrar_entrega(1,1,2,date.today())
        db.session.rollback()
        self.assertEqual(db.session.get(Equipo,1).disponible, 1)

    def test_renovacion(self):
        with self.assertRaises(IntegrityError):
            registrar_entrega(1,1,1,date.today(),date.today())
        db.session.rollback()
