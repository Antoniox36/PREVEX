from flask_wtf import FlaskForm

from wtforms import (
    DateField,
    SelectField,
    SelectChoice
)

from wtforms.validators import (
    Optional,
    ValidationError
)


TIPOS = {

    "resumen": "Resumen de seguridad por área",

    "personal": "Directorio de personal",

    "riesgos": "Matriz de riesgos",

    "incidentes": "Accidentes e incidentes",

    "inventario": "Inventario de protección",

    "entregas": "Entregas de protección",

    "inspecciones": "Inspecciones y hallazgos",

    "medidas": "Medidas correctivas"
}


class ReporteForm(FlaskForm):

    tipo = SelectField(
        "Reporte",
        choices=[
            SelectChoice(
                clave,
                nombre
            )
            for clave, nombre in TIPOS.items()
        ]
    )

    area = SelectField(
        "Área",
        coerce=int,
        default=0
    )

    desde = DateField(
        "Desde",
        validators=[
            Optional()
        ]
    )

    hasta = DateField(
        "Hasta",
        validators=[
            Optional()
        ]
    )


    def validate_tipo(self, campo):

        if (
            campo.data == "inventario"
            and self.area.data
        ):

            raise ValidationError(
                "El inventario es general."
            )

        if campo.data in (
            "resumen",
            "personal",
            "inventario"
        ) and (
            self.desde.data or self.hasta.data
        ):

            raise ValidationError(
                "Este reporte no admite fechas."
            )


    def validate_hasta(self, campo):

        if (
            campo.data
            and self.desde.data
            and campo.data < self.desde.data
        ):

            raise ValidationError(
                "La fecha final debe ser igual "
                "o posterior a la inicial."
            )