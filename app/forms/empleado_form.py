from flask_wtf import FlaskForm

from wtforms import (
    StringField,
    SelectField
)

from wtforms.validators import (
    DataRequired,
    Length
)


def texto(titulo, limite):

    return StringField(
        titulo,

        filters=[
            lambda s: (s or "").strip()
        ],

        validators=[
            DataRequired(
                message="Campo obligatorio."
            ),

            Length(
                max=limite,
                message=f"Máximo {limite} caracteres."
            )
        ]
    )


class EmpleadoForm(FlaskForm):

    codigo = texto(
        "Código",
        20
    )

    nombres = texto(
        "Nombres",
        100
    )

    apellidos = texto(
        "Apellidos",
        100
    )

    area_id = SelectField(
        "Área",
        coerce=int,
        validators=[
            DataRequired()
        ]
    )

    puesto_id = SelectField(
        "Puesto",
        coerce=int,
        validators=[
            DataRequired()
        ]
    )