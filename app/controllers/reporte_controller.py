from datetime import datetime

from flask import (
    Blueprint,
    request,
    send_file,
    abort
)

from flask_login import current_user

from app.extensions import db

from app.models import (
    Area,
    Empresa
)

from app.forms.reporte_form import (
    ReporteForm,
    TIPOS
)

from app.services.empleado_service import catalogo

from app.services.gestion_seguimiento import (
    acceso,
    vista
)

from app.services.reporte_service import (
    datos_reporte
)

from app.services.reporte_pdf import pdf

from app.services.reporte_excel import excel


reportes_bp = Blueprint(

    "reportes",

    __name__,

    url_prefix="/reportes"
)


@reportes_bp.route(

    "",

    methods=["GET", "POST"]
)
@acceso
def index():

    f = ReporteForm()

    areas = catalogo(Area)

    f.area.choices = [

        (0, "Todas las áreas")

    ] + [

        (a.id, a.nombre)

        for a in areas
    ]


    # ==========================================
    # MOSTRAR FORMULARIO
    # ==========================================

    if not f.validate_on_submit():

        return vista(

            "reportes/index",

            "Reportes",

            f=f
        )


    # ==========================================
    # VALIDACIÓN DEL FORMATO
    # ==========================================

    ext = request.form.get(
        "formato"
    )

    if ext not in (
        "pdf",
        "xlsx"
    ):

        abort(400)


    tipo = f.tipo.data


    if f.area.data:

        areas = [

            a for a in areas

            if a.id == f.area.data
        ]


    inicio = f.desde.data

    fin = f.hasta.data


    # ==========================================
    # CONSULTAR INFORMACIÓN
    # ==========================================

    cab, filas = datos_reporte(

        tipo,

        areas,

        inicio,

        fin
    )


    ahora = datetime.now()

    filtros = dict(

        f.area.choices

    )[f.area.data]


    if inicio or fin:

        filtros += (

            f" | Desde {inicio or 'el inicio'} "

            f"hasta {fin or 'el último registro'}"
        )


    info = [

        db.session.get(
            Empresa,
            1
        ).nombre,

        TIPOS[tipo],

        filtros,

        f"{current_user.nombre_visible} | "
        f"{ahora:%d/%m/%Y %H:%M}"
    ]


    # ==========================================
    # GENERAR ARCHIVO
    # ==========================================

    generar = (

        pdf if ext == "pdf" else excel
    )

    archivo = generar(

        info,

        cab.split("|"),

        filas
    )


    respuesta = send_file(

        archivo,

        as_attachment=True,

        download_name=(

            f"PREVEX_{tipo}_"

            f"{ahora:%Y%m%d_%H%M%S}.{ext}"
        )
    )

    respuesta.cache_control.no_store = True

    return respuesta