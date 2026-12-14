from flask_wtf import FlaskForm

from wtforms import (
    StringField,
    SelectField,
    PasswordField,
    BooleanField
)

from wtforms.validators import (
    DataRequired,
    Length,
    Regexp,
    Optional,
    EqualTo
)


def texto(titulo, limite, obligatorio=False, extra=()):

    reglas = [

        DataRequired("Campo obligatorio.")
        if obligatorio
        else Optional(),

        Length(
            max=limite,
            message=f"Máximo {limite} caracteres."
        ),

        *extra
    ]

    return StringField(

        titulo,

        reglas,

        filters=[
            lambda s: (s or "").strip()
        ]
    )


# ==========================================
# INFORMACIÓN EMPRESARIAL
# ==========================================

class EmpresaForm(FlaskForm):

    nombre = texto(
        "Nombre de la empresa",
        150,
        True
    )

    actividad_economica = texto(
        "Actividad económica",
        200,
        True
    )

    direccion = texto(
        "Dirección",
        250
    )

    municipio = texto(
        "Municipio",
        100
    )

    departamento = texto(
        "Departamento",
        100
    )

    telefono = texto(
        "Teléfono",
        20
    )

    correo = texto(

        "Correo electrónico",

        150,

        extra=[
            Regexp(
                r"^[^@\s]+@[^@\s]+\.[^@\s]+$",
                message="Correo inválido."
            )
        ]
    )


# ==========================================
# CONFIRMACIÓN ADMINISTRATIVA
# ==========================================

class Confirmar(FlaskForm):

    actual = PasswordField(

        "Tu contraseña de administrador",

        [
            DataRequired(
                "Confirma tu contraseña."
            )
        ],

        render_kw={
            "autocomplete": "current-password"
        }
    )


# ==========================================
# CONTRASEÑAS
# ==========================================

class ClaveForm(Confirmar):

    nueva = PasswordField(

        "Nueva contraseña",

        [
            DataRequired(
                "Escribe la contraseña."
            ),

            Length(
                min=12,
                max=128,
                message="Usa entre 12 y 128 caracteres."
            )
        ],

        render_kw={
            "autocomplete": "new-password"
        }
    )

    repetir = PasswordField(

        "Repetir nueva contraseña",

        [
            EqualTo(
                "nueva",
                message="Las contraseñas no coinciden."
            )
        ],

        render_kw={
            "autocomplete": "new-password"
        }
    )


# ==========================================
# REGISTRO DE USUARIOS
# ==========================================

class AltaForm(ClaveForm):

    username = texto(

        "Usuario",

        50,

        True,

        [
            Regexp(

                r"^[a-zA-Z0-9_.-]{3,50}$",

                message=(
                    "Usa 3 a 50 letras sin tildes, "
                    "números, punto, guion o guion bajo."
                )
            )
        ]
    )

    empleado_id = SelectField(

        "Empleado",

        coerce=int,

        validators=[
            DataRequired(
                "Selecciona un empleado."
            )
        ]
    )

    rol_id = SelectField(

        "Rol",

        coerce=int,

        validators=[
            DataRequired(
                "Selecciona un rol."
            )
        ]
    )


# ==========================================
# ADMINISTRACIÓN DE ACCESOS
# ==========================================

class AccesoForm(Confirmar):

    rol_id = SelectField(
        "Rol",
        coerce=int
    )

    activo = BooleanField(
        "Cuenta activa"
    )