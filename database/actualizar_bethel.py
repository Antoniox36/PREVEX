from app import create_app
from app.extensions import db

from app.models import (
    Empresa,
    Area,
    Puesto,
    Empleado
)


def actualizar_empresa():

    try:

        empresa = db.session.get(Empresa, 1)

        if empresa is None:
            raise ValueError(
                "No existe una empresa registrada."
            )

        if empresa.nombre not in (
            "Comercial La Esperanza",
            "Tienda y Lácteos Bethel"
        ):
            raise ValueError(
                "La empresa registrada no corresponde "
                "a los datos de demostración."
            )

        print("=" * 60)
        print("      PREVEX - ACTUALIZACIÓN EMPRESARIAL")
        print("=" * 60)

        print(f"Empresa anterior: {empresa.nombre}")

        # Actualizar información empresarial
        empresa.nombre = "Tienda y Lácteos Bethel"

        empresa.actividad_economica = (
            "Comercialización de productos de consumo "
            "diario, lácteos y derivados"
        )

        # Comprobar si existe el área
        area = db.session.scalar(
            db.select(Area).filter_by(
                nombre="Refrigeración y lácteos",
                empresa_id=empresa.id
            )
        )

        if area is None:

            area = Area(
                empresa=empresa,
                nombre="Refrigeración y lácteos",
                descripcion=(
                    "Área destinada a la conservación "
                    "y comercialización de productos lácteos."
                )
            )

            db.session.add(area)
            db.session.flush()

            print("Área de lácteos creada.")

        else:
            print("El área de lácteos ya existe.")

        # Comprobar si existe el puesto
        puesto = db.session.scalar(
            db.select(Puesto).filter_by(
                nombre="Encargado de lácteos",
                empresa_id=empresa.id
            )
        )

        if puesto is None:

            puesto = Puesto(
                empresa=empresa,
                nombre="Encargado de lácteos",
                descripcion=(
                    "Responsable de la atención y "
                    "organización del área de lácteos."
                )
            )

            db.session.add(puesto)
            db.session.flush()

            print("Puesto de encargado de lácteos creado.")

        else:
            print("El puesto de lácteos ya existe.")

        # Reasignar empleado de demostración
        empleado = db.session.scalar(
            db.select(Empleado).filter_by(
                codigo="EMP-009"
            )
        )

        if empleado is None:
            raise ValueError(
                "No se encontró el empleado EMP-009."
            )

        if empleado.nombre_completo != "Clara Sol":
            raise ValueError(
                "El empleado EMP-009 fue modificado. "
                "Se cancela la actualización."
            )

        empleado.area = area
        empleado.puesto = puesto

        # Confirmar cambios
        db.session.commit()

        print("-" * 60)
        print(f"Empresa actual: {empresa.nombre}")
        print(f"Empleado: {empleado.nombre_completo}")
        print(f"Área: {empleado.area.nombre}")
        print(f"Puesto: {empleado.puesto.nombre}")
        print("-" * 60)

        print("Actualización completada correctamente.")
        print("=" * 60)

    except Exception as error:

        db.session.rollback()

        print("Error durante la actualización.")
        print(str(error))

        raise


if __name__ == "__main__":

    app = create_app()

    with app.app_context():
        actualizar_empresa()