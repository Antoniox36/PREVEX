from datetime import datetime

from flask_wtf import FlaskForm

from wtforms import (
    SelectField,
    TextAreaField,
    DateTimeLocalField
)

from wtforms.validators import (
    DataRequired,
    ValidationError
)


ROLES = (
    "Afectado",
    "Testigo",
    "Informante"
)


class EventoForm(FlaskForm):

    tipo = SelectField(
        "Tipo",
        choices=[
            "Incidente",
            "Accidente"
        ]
    )

    fecha_hora = DateTimeLocalField(
        "Fecha y hora",
        default=datetime.now,
        format="%Y-%m-%dT%H:%M",
        validators=[
            DataRequired(
                message="Fecha inválida."
            )
        ]
    )

    area_id = SelectField(
        "Área",
        coerce=int,
        validators=[
            DataRequired()
        ]
    )

    riesgo_id = SelectField(
        "Riesgo asociado",
        coerce=int
    )

    descripcion = TextAreaField(
        "Descripción",
        validators=[
            DataRequired(
                message="Describa lo ocurrido."
            )
        ]
    )

    accion_inmediata = TextAreaField(
        "Acción inmediata"
    )

    def validate_fecha_hora(self, campo):

        if campo.data and campo.data > datetime.now():

            raise ValidationError(
                "La fecha no puede ser futura."
            )