from app.extensions import db

from app.models import (
    Incidente,
    IncidenteEmpleado,
    Riesgo
)

from app.forms.incidente_form import ROLES


def guardar(evento, form, roles):

    # Validación de participantes

    if not roles or any(
        v not in ROLES
        for v in roles.values()
    ):

        raise ValueError(
            "Seleccione al menos un participante "
            "con un rol válido."
        )

    # Validación del riesgo asociado

    riesgo = (
        db.session.get(
            Riesgo,
            form.riesgo_id.data
        )
        if form.riesgo_id.data
        else None
    )

    if form.riesgo_id.data and (
        not riesgo
        or riesgo.area_id != form.area_id.data
    ):

        raise ValueError(
            "El riesgo debe pertenecer "
            "al área seleccionada."
        )

    fila = evento or Incidente()

    fila.tipo = form.tipo.data

    fila.fecha_hora = form.fecha_hora.data

    fila.area_id = form.area_id.data

    fila.riesgo_id = (
        form.riesgo_id.data or None
    )

    fila.descripcion = (
        form.descripcion.data.strip()
    )

    fila.accion_inmediata = (
        form.accion_inmediata.data or ""
    ).strip() or None

    # Participaciones existentes

    actuales = {
        p.empleado_id: p
        for p in fila.participantes
    }

    # Retirar participaciones eliminadas

    for id, p in actuales.items():

        if id not in roles:

            db.session.delete(p)

    # Agregar o actualizar participantes

    for id, rol in roles.items():

        if id in actuales:

            actuales[id].participacion = rol

        else:

            fila.participantes.append(
                IncidenteEmpleado(
                    empleado_id=id,
                    participacion=rol
                )
            )

    db.session.add(fila)

    db.session.commit()

    return fila