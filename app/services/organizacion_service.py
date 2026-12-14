"""
PREVEX
Gestión de áreas y puestos de trabajo.
"""

from sqlalchemy.orm import selectinload
from sqlalchemy.exc import IntegrityError

from app.extensions import db

from app.models import (
    Area,
    Puesto
)


MODELOS = {
    "areas": Area,
    "puestos": Puesto
}


def obtener_modelo(tipo):

    if tipo not in MODELOS:

        raise ValueError(
            "Tipo de organización inválido."
        )

    return MODELOS[tipo]


def consultar_registros(
    tipo,
    busqueda="",
    estado="",
    empresa_id=1
):

    modelo = obtener_modelo(tipo)

    consulta = (
        db.select(modelo)
        .options(
            selectinload(modelo.empleados)
        )
        .where(
            modelo.empresa_id == empresa_id
        )
        .order_by(
            modelo.nombre
        )
    )

    if estado == "activo":

        consulta = consulta.where(
            modelo.activo.is_(True)
        )

    elif estado == "inactivo":

        consulta = consulta.where(
            modelo.activo.is_(False)
        )

    registros = db.session.scalars(
        consulta
    ).all()

    if busqueda:

        texto = busqueda.strip().casefold()

        registros = [
            registro
            for registro in registros
            if (
                texto in registro.nombre.casefold()

                or texto in (
                    registro.descripcion or ""
                ).casefold()

                or texto in (
                    getattr(
                        registro,
                        "ubicacion",
                        ""
                    ) or ""
                ).casefold()
            )
        ]

    return registros


def obtener_registro(
    tipo,
    registro_id,
    empresa_id=1
):

    modelo = obtener_modelo(tipo)

    return db.one_or_404(
        db.select(modelo).where(
            modelo.id == registro_id,
            modelo.empresa_id == empresa_id
        )
    )


def empleados_activos(registro):

    return sum(
        empleado.activo
        for empleado in registro.empleados
    )


def calcular_estadisticas(registros):

    return {

        "total": len(registros),

        "activos": sum(
            registro.activo
            for registro in registros
        ),

        "inactivos": sum(
            not registro.activo
            for registro in registros
        ),

        "empleados": sum(
            empleados_activos(registro)
            for registro in registros
        )
    }


def guardar_registro(
    tipo,
    formulario,
    registro=None,
    empresa_id=1
):

    modelo = obtener_modelo(tipo)

    nombre = formulario.nombre.data.strip()

    consulta = db.select(modelo).where(
        modelo.empresa_id == empresa_id
    )

    existentes = db.session.scalars(
        consulta
    ).all()

    for existente in existentes:

        mismo_nombre = (
            existente.nombre.strip().casefold()
            == nombre.casefold()
        )

        mismo_registro = (
            registro is not None
            and existente.id == registro.id
        )

        if mismo_nombre and not mismo_registro:

            raise ValueError(
                "Ya existe un registro con ese nombre."
            )

    if registro is None:

        registro = modelo(
            empresa_id=empresa_id,
            activo=True
        )

    registro.nombre = nombre

    registro.descripcion = (
        formulario.descripcion.data or None
    )

    if tipo == "areas":

        registro.ubicacion = (
            formulario.ubicacion.data or None
        )

    try:

        db.session.add(registro)

        db.session.commit()

        return registro

    except IntegrityError as error:

        db.session.rollback()

        raise ValueError(
            "No se pudo guardar. Revise los datos ingresados."
        ) from error

    except Exception:

        db.session.rollback()

        raise


def cambiar_estado(registro):

    if registro.activo:

        cantidad = empleados_activos(registro)

        if cantidad > 0:

            raise ValueError(
                f"No se puede desactivar este registro. "
                f"Tiene {cantidad} empleado(s) activo(s) asignados."
            )

    try:

        registro.activo = not registro.activo

        db.session.commit()

        return registro.activo

    except Exception:

        db.session.rollback()

        raise