from datetime import date

from flask_wtf import FlaskForm

from wtforms import (
    StringField,
    IntegerField,
    SelectField,
    DateField
)

from wtforms.validators import (
    DataRequired,
    InputRequired,
    NumberRange,
    Length,
    Optional,
    ValidationError
)


def numero(titulo, minimo=0):

    return IntegerField(
        titulo,
        default=minimo,
        validators=[
            InputRequired(),
            NumberRange(
                min=minimo,
                max=999999,
                message="Cantidad fuera de rango."
            )
        ]
    )


class EquipoForm(FlaskForm):

    codigo = StringField(
        "Código",
        validators=[
            DataRequired(),
            Length(max=30)
        ]
    )

    nombre = StringField(
        "Nombre",
        validators=[
            DataRequired(),
            Length(max=120)
        ]
    )

    stock_minimo = numero(
        "Existencias mínimas"
    )

    entrada = numero(
        "Unidades a ingresar"
    )


class EntregaForm(FlaskForm):

    empleado_id = SelectField(
        "Empleado",
        coerce=int,
        validators=[
            DataRequired()
        ]
    )

    cantidad = numero(
        "Cantidad",
        1
    )

    fecha_entrega = DateField(
        "Fecha de entrega",
        default=date.today,
        validators=[
            DataRequired()
        ]
    )

    fecha_renovacion = DateField(
        "Próxima renovación (opcional)",
        validators=[
            Optional()
        ]
    )

    def validate_fecha_entrega(self, campo):

        if campo.data and campo.data > date.today():

            raise ValidationError(
                "La entrega no puede ser futura."
            )

    def validate_fecha_renovacion(self, campo):

        if (
            campo.data
            and self.fecha_entrega.data
            and campo.data <= self.fecha_entrega.data
        ):

            raise ValidationError(
                "La renovación debe ser posterior "
                "a la entrega."
            )