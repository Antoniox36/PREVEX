from flask_wtf import FlaskForm

from wtforms import (
    StringField,
    TextAreaField,
    SubmitField
)

from wtforms.validators import (
    DataRequired,
    Length,
    Optional
)


def limpiar_texto(valor):

    return valor.strip() if valor else valor


class OrganizacionForm(FlaskForm):

    nombre = StringField(
        "Nombre",
        validators=[
            DataRequired(
                message="Ingrese un nombre."
            ),
            Length(
                min=2,
                max=100,
                message="El nombre debe tener entre 2 y 100 caracteres."
            )
        ],
        filters=[limpiar_texto]
    )

    descripcion = TextAreaField(
        "Descripción",
        validators=[
            Optional(),
            Length(
                max=500,
                message="La descripción admite hasta 500 caracteres."
            )
        ],
        filters=[limpiar_texto]
    )

    submit = SubmitField("Guardar")


class AreaForm(OrganizacionForm):

    ubicacion = StringField(
        "Ubicación",
        validators=[
            Optional(),
            Length(
                max=150,
                message="La ubicación admite hasta 150 caracteres."
            )
        ],
        filters=[limpiar_texto]
    )


class PuestoForm(OrganizacionForm):

    pass


class EstadoOrganizacionForm(FlaskForm):

    submit = SubmitField("Confirmar")