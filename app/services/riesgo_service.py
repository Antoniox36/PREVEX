"""
PREVEX
Servicio de gestión de riesgos laborales.
"""

from sqlalchemy.orm import joinedload

from app.extensions import db

from app.models import (
    Area,
    CategoriaRiesgo,
    Riesgo
)


def obtener_areas():

    return db.session.scalars(
        db.select(Area)
        .where(Area.activo.is_(True))
        .order_by(Area.nombre)
    ).all()


def obtener_categorias():

    return db.session.scalars(
        db.select(CategoriaRiesgo)
        .order_by(CategoriaRiesgo.nombre)
    ).all()


def preparar_formulario(formulario, riesgo=None):

    areas = obtener_areas()

    if riesgo and all(
        area.id != riesgo.area_id
        for area in areas
    ):
        areas.append(riesgo.area)

    formulario.area_id.choices = [
        (area.id, area.nombre)
        for area in areas
    ]

    formulario.categoria_id.choices = [
        (categoria.id, categoria.nombre)
        for categoria in obtener_categorias()
    ]


def consultar_riesgos(
    busqueda="",
    area_id=None,
    nivel="",
    estado="",
    categoria_id=None
):

    consulta = (
        db.select(Riesgo)
        .options(
            joinedload(Riesgo.area),
            joinedload(Riesgo.categoria)
        )
        .order_by(
            Riesgo.fecha_identificacion.desc(),
            Riesgo.id.desc()
        )
    )

    if area_id:

        consulta = consulta.where(
            Riesgo.area_id == area_id
        )

    if categoria_id:

        consulta = consulta.where(
            Riesgo.categoria_id == categoria_id
        )

    if estado:

        consulta = consulta.where(
            Riesgo.estado == estado
        )

    riesgos = db.session.scalars(
        consulta
    ).all()

    if busqueda:

        texto = busqueda.strip().casefold()

        riesgos = [
            riesgo
            for riesgo in riesgos
            if (
                texto in riesgo.descripcion.casefold()
                or texto in riesgo.area.nombre.casefold()
                or texto in riesgo.categoria.nombre.casefold()
            )
        ]

    if nivel:

        riesgos = [
            riesgo
            for riesgo in riesgos
            if riesgo.nivel == nivel
        ]

    return riesgos


def guardar_riesgo(formulario, riesgo=None):

    if riesgo is None:
        riesgo = Riesgo()

    riesgo.descripcion = formulario.descripcion.data

    riesgo.area_id = formulario.area_id.data

    riesgo.categoria_id = formulario.categoria_id.data

    riesgo.fecha_identificacion = (
        formulario.fecha_identificacion.data
    )

    riesgo.probabilidad = formulario.probabilidad.data

    riesgo.severidad = formulario.severidad.data

    riesgo.estado = formulario.estado.data

    try:

        db.session.add(riesgo)

        db.session.commit()

        return riesgo

    except Exception:

        db.session.rollback()

        raise


def obtener_estadisticas(riesgos):

    return {

        "total": len(riesgos),

        "criticos": sum(
            riesgo.nivel == "Crítico"
            for riesgo in riesgos
        ),

        "seguimiento": sum(
            riesgo.estado == "En seguimiento"
            for riesgo in riesgos
        ),

        "controlados": sum(
            riesgo.estado == "Controlado"
            for riesgo in riesgos
        )
    }