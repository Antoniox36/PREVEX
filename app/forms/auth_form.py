from flask_wtf import FlaskForm

from wtforms import (
    StringField,
    PasswordField,
    SubmitField
)

from wtforms.validators import (
    DataRequired,
    Length
)


class LoginForm(FlaskForm):
    """Formulario de inicio de sesión de PREVEX."""

    username = StringField(
        "Usuario",
        filters=[
            lambda valor: valor.strip() if valor else valor
        ],
        validators=[
            DataRequired(
                message="Ingrese su nombre de usuario."
            ),
            Length(
                min=3,
                max=50,
                message=(
                    "El usuario debe contener "
                    "entre 3 y 50 caracteres."
                )
            )
        ],
        render_kw={
            "placeholder": "Ingrese su usuario",
            "autocomplete": "username",
            "maxlength": "50"
        }
    )

    password = PasswordField(
        "Contraseña",
        validators=[
            DataRequired(
                message="Ingrese su contraseña."
            )
        ],
        render_kw={
            "placeholder": "Ingrese su contraseña",
            "autocomplete": "current-password"
        }
    )

    submit = SubmitField(
        "Ingresar"
    )