from datetime import date

from flask import (
    render_template,
    flash,
    redirect,
    url_for,
    current_app
)

from sqlalchemy.exc import SQLAlchemyError

from app.extensions import db

from app.models import (
    Empresa,
    Empleado,
    Riesgo,
    Incidente,
    Hallazgo,
    Inspeccion,
    MedidaCorrectiva
)

from app.services.dashboard_service import panel

from app.services.empleado_service import personal

from app.utils.decorators import roles_requeridos


acceso = roles_requeridos(
    "Administrador",
    "Supervisor"
)


def vista(archivo, titulo, **datos):

    return render_template(

        archivo + ".html",

        titulo=titulo,

        hoy=date.today(),

        empresa=db.session.get(
            Empresa,
            1
        ),

        datos=panel(),

        **datos
    )


def personas():

    q = personal().where(

        Empleado.activo.is_(True)

    ).order_by(

        Empleado.apellidos
    )

    return [

        (
            x.id,
            x.nombre_completo
        )

        for x in db.session.scalars(q)
    ]


def consulta(modelo):

    area = Inspeccion.area.has(
        empresa_id=1
    )

    if modelo is Hallazgo:

        filtro = Hallazgo.inspeccion.has(
            area
        )

    elif modelo is MedidaCorrectiva:

        filtro = modelo.responsable_id.in_(

            personal().with_only_columns(
                Empleado.id
            )
        )

    else:

        filtro = modelo.area.has(
            empresa_id=1
        )

    return db.select(
        modelo
    ).where(
        filtro
    )


def obtener(modelo, id):

    return db.one_or_404(

        consulta(modelo).where(
            modelo.id == id
        )
    )


def origenes():

    yield "", "Seleccione un origen"

    modelos = [

        ("hallazgo", Hallazgo),

        ("incidente", Incidente),

        ("riesgo", Riesgo)
    ]

    for tipo, modelo in modelos:

        q = consulta(modelo).order_by(
            modelo.id.desc()
        )

        for x in db.session.scalars(q):

            area = (

                x.inspeccion.area

                if modelo is Hallazgo

                else x.area
            )

            yield (

                f"{tipo}:{x.id}",

                f"{tipo.capitalize()} #{x.id} · "
                f"{area.nombre} · {x.descripcion}"
            )


def guardar(objeto, destino, padre=None):

    try:

        db.session.add(objeto)

        db.session.commit()

        flash(
            "Operación registrada correctamente.",
            "success"
        )

        return redirect(

            url_for(

                destino + ".detalle",

                id=padre or objeto.id
            )
        )

    except SQLAlchemyError:

        db.session.rollback()

        current_app.logger.exception(
            "Error de seguimiento"
        )

        flash(
            "No se pudo guardar. Revisa los datos.",
            "danger"
        )

        return redirect(

            url_for(
                destino + ".index"
            )
        )