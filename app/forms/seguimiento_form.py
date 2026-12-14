from datetime import date

from flask_wtf import FlaskForm

from wtforms import (
    DateField,
    SelectField,
    TextAreaField
)

from wtforms.validators import (
    DataRequired,
    Length
)


def texto(titulo):

    return TextAreaField(
        titulo,

        [
            DataRequired("Escribe un texto."),
            Length(max=500)
        ],

        filters=[
            lambda s: (s or "").strip()
        ],

        render_kw={
            "maxlength": 500
        }
    )


class Agenda(FlaskForm):

    area = SelectField(
        "Área",
        coerce=int
    )

    persona = SelectField(
        "Inspector",
        coerce=int
    )

    fecha = DateField(
        "Fecha programada",
        [DataRequired()],
        default=date.today
    )


class Revision(FlaskForm):

    fecha = DateField(
        "Fecha realizada",
        [DataRequired()],
        default=date.today
    )

    notas = texto(
        "Observaciones"
    )


class Resultado(FlaskForm):

    riesgo = SelectField(
        "Riesgo del área (opcional)",
        coerce=int
    )

    notas = texto(
        "Descripción del hallazgo"
    )


class Accion(FlaskForm):

    origen = SelectField(
        "Origen",

        [
            DataRequired(
                "Selecciona un origen."
            )
        ]
    )

    persona = SelectField(
        "Responsable",
        coerce=int
    )

    fecha = DateField(
        "Fecha límite",
        [DataRequired()],
        default=date.today
    )

    notas = texto(
        "Medida correctiva"
    )


class Solucion(FlaskForm):

    notas = texto(
        "Solución aplicada"
    )