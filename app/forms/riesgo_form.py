from datetime import date

from flask_wtf import FlaskForm

from wtforms import (
    TextAreaField,
    SelectField,
    SelectChoice,
    DateField,
    SubmitField
)

from wtforms.validators import (
    InputRequired,
    Length,
    ValidationError
)


class RiesgoForm(FlaskForm):

    descripcion = TextAreaField(
        "Descripción del riesgo",
        validators=[
            InputRequired(
                message="Ingrese la descripción del riesgo."
            ),
            Length(
                min=5,
                max=500,
                message="La descripción debe tener entre 5 y 500 caracteres."
            )
        ],
        filters=[
            lambda valor: valor.strip()
            if valor else valor
        ]
    )

    area_id = SelectField(
        "Área de trabajo",
        coerce=int,
        validators=[
            InputRequired(
                message="Seleccione un área."
            )
        ]
    )

    categoria_id = SelectField(
        "Categoría",
        coerce=int,
        validators=[
            InputRequired(
                message="Seleccione una categoría."
            )
        ]
    )

    fecha_identificacion = DateField(
        "Fecha de identificación",
        default=date.today,
        validators=[
            InputRequired(
                message="Seleccione una fecha."
            )
        ]
    )

    probabilidad = SelectField(
        "Probabilidad",
        coerce=int,
        default=1,
        choices=[
            SelectChoice("1", "1 - Muy baja"),
            SelectChoice("2", "2 - Baja"),
            SelectChoice("3", "3 - Media"),
            SelectChoice("4", "4 - Alta"),
            SelectChoice("5", "5 - Muy alta")
        ],
        validators=[
            InputRequired()
        ]
    )

    severidad = SelectField(
        "Severidad",
        coerce=int,
        default=1,
        choices=[
            SelectChoice("1", "1 - Insignificante"),
            SelectChoice("2", "2 - Menor"),
            SelectChoice("3", "3 - Moderada"),
            SelectChoice("4", "4 - Grave"),
            SelectChoice("5", "5 - Muy grave")
        ],
        validators=[
            InputRequired()
        ]
    )

    estado = SelectField(
        "Estado",
        choices=[
            SelectChoice(
                "Abierto",
                "Abierto"
            ),
            SelectChoice(
                "En seguimiento",
                "En seguimiento"
            ),
            SelectChoice(
                "Controlado",
                "Controlado"
            )
        ],
        default="Abierto",
        validators=[
            InputRequired()
        ]
    )

    submit = SubmitField(
        "Guardar riesgo"
    )

    def validate_fecha_identificacion(self, campo):

        if campo.data and campo.data > date.today():

            raise ValidationError(
                "La fecha de identificación no puede ser futura."
            )