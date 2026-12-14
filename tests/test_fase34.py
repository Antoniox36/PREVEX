import unittest
from datetime import date, timedelta
from flask import Flask
from sqlalchemy import text
from sqlalchemy.exc import IntegrityError
from app.extensions import db
from app.models import (Empresa, Area, Puesto, Empleado, Inspeccion, Hallazgo,
                        MedidaCorrectiva, CategoriaRiesgo, Riesgo)


class Seguimiento(unittest.TestCase):
    def setUp(self):
        app = Flask(__name__)
        app.config["SQLALCHEMY_DATABASE_URI"] = "sqlite:///:memory:"
        db.init_app(app)
        ctx = app.app_context()
        ctx.push()
        self.addCleanup(ctx.pop)
        db.session.execute(text("PRAGMA foreign_keys=ON"))
        db.create_all()
        self.dia = date(2026, 12, 10)
        empresa = Empresa(id=1, nombre="Demo", actividad_economica="Tienda")
        area = Area(id=1, nombre="Bodega", empresa=empresa)
        puesto = Puesto(id=1, nombre="Auxiliar", empresa=empresa)
        empleados = [Empleado(id=i, codigo=f"E{i}", nombres="Demo", apellidos=str(i),
                              area=area, puesto=puesto) for i in (1, 2)]
        db.session.add_all([empresa, area, puesto, *empleados])
        db.session.flush()
        visita = Inspeccion(area_id=1, inspector_id=2, fecha_programada=self.dia,
                            fecha_realizada=self.dia)
        riesgo = Riesgo(area_id=1, categoria=CategoriaRiesgo(nombre="Locativo"),
                        descripcion="Tropiezo", fecha_identificacion=self.dia,
                        probabilidad=3, severidad=2)
        hallazgo = Hallazgo(inspeccion=visita, riesgo=riesgo, descripcion="Cajas en pasillo")
        db.session.add(hallazgo)
        db.session.commit()
        self.medida = MedidaCorrectiva(hallazgo_id=hallazgo.id, responsable_id=1,
            descripcion="Reubicar cajas", fecha_asignacion=self.dia,
            fecha_limite=self.dia + timedelta(days=2))
        self.riesgo_id = riesgo.id

    def rechazar(self):
        db.session.add(self.medida)
        with self.assertRaises(IntegrityError):
            db.session.flush()
        db.session.rollback()

    def test_ciclo(self):
        m = self.medida
        db.session.add(m)
        db.session.commit()
        self.assertEqual(m.hallazgo.inspeccion.estado, "Realizada")
        self.assertEqual(m.estado, "Pendiente")
        self.assertTrue(m.vencida(self.dia + timedelta(days=3)))
        m.solucion, m.fecha_ejecucion = "Cajas reubicadas", self.dia
        db.session.commit()
        self.assertEqual(m.estado, "Por verificar")
        m.verificador_id, m.fecha_verificacion = 2, self.dia
        db.session.commit()
        self.assertEqual(m.estado, "Cerrada")
        self.assertFalse(m.vencida(self.dia + timedelta(days=3)))

    def test_sin_origen(self):
        self.medida.hallazgo_id = None
        self.rechazar()

    def test_doble_origen(self):
        self.medida.riesgo_id = self.riesgo_id
        self.rechazar()

    def test_plazo_invalido(self):
        self.medida.fecha_limite = self.dia - timedelta(days=1)
        self.rechazar()

    def test_cierre_sin_solucion(self):
        self.medida.verificador_id = 2
        self.medida.fecha_verificacion = self.dia
        self.rechazar()

    def test_responsable_inexistente(self):
        self.medida.responsable_id = 999
        self.rechazar()
