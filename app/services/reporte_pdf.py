from io import BytesIO

from datetime import (
    date,
    datetime
)

from xml.sax.saxutils import escape

from reportlab.lib.pagesizes import (
    A4,
    landscape
)

from reportlab.lib.styles import ParagraphStyle

from reportlab.platypus import (
    SimpleDocTemplate,
    Paragraph,
    LongTable
)


def pdf(info, columnas, filas):

    salida = BytesIO()

    doc = SimpleDocTemplate(

        salida,

        pagesize=landscape(A4),

        leftMargin=30,

        rightMargin=30,

        topMargin=92,

        bottomMargin=45,

        title=info[1]
    )


    # ==========================================
    # ENCABEZADO Y PIE DE PÁGINA
    # ==========================================

    def pagina(c, d):

        c.setFillColor("#102039")

        c.setFont(
            "Helvetica-Bold",
            15
        )

        c.drawString(
            36,
            557,
            "PREVEX  /  " + info[1]
        )

        c.setFont(
            "Helvetica",
            10
        )

        c.drawString(
            36,
            538,
            info[0]
        )

        c.drawString(
            36,
            521,
            info[2]
        )

        c.setStrokeColor("#D35400")

        c.line(
            36,
            512,
            806,
            512
        )

        c.drawString(
            36,
            24,
            "Generado por " + info[3]
        )

        c.drawRightString(
            806,
            24,
            f"Página {d.page}"
        )


    # ==========================================
    # FORMATO DE CELDAS
    # ==========================================

    def celda(x, titulo=False):

        if isinstance(x, datetime):

            x = x.strftime(
                "%d/%m/%Y %H:%M"
            )

        elif isinstance(x, date):

            x = x.strftime(
                "%d/%m/%Y"
            )

        estilo = ParagraphStyle(

            "dato",

            fontSize=8,

            leading=10,

            fontName=(

                "Helvetica-Bold"

                if titulo

                else "Helvetica"
            ),

            textColor=(

                "#FFFFFF"

                if titulo

                else "#102039"
            )
        )

        texto = str(
            x if x not in (None, "") else "-"
        )

        return Paragraph(
            escape(texto),
            estilo
        )


    # ==========================================
    # PREPARACIÓN DE DATOS
    # ==========================================

    datos = [

        [
            celda(x, True)

            for x in columnas
        ]
    ]

    datos.extend(

        [
            celda(x)

            for x in fila
        ]

        for fila in filas
    )


    # ==========================================
    # DISTRIBUCIÓN GENERAL DE COLUMNAS
    # ==========================================

    pesos = [

        0.45 if c == "ID"

        else 2 if c in (

            "Descripción",

            "Medida",

            "Solución",

            "Riesgo",

            "Hallazgos",

            "Observaciones",

            "Acción inmediata"
        )

        else 1

        for c in columnas
    ]


    # ==========================================
    # DISTRIBUCIÓN ESPECIAL DE MEDIDAS
    # ==========================================

    if "Medida" in columnas:

        pesos = [

            30,     # ID

            85,     # Área

            65,     # Origen

            110,    # Medida

            72,     # Responsable

            57,     # Asignada

            57,     # Plazo

            62,     # Estado

            105,    # Solución

            68,     # Verificó

            57      # Cierre

        ]


    # ==========================================
    # CONSTRUCCIÓN DE LA TABLA
    # ==========================================

    tabla = LongTable(

        datos,

        colWidths=[

            768 * p / sum(pesos)

            for p in pesos
        ],

        repeatRows=1,

        splitInRow=1,

        style=[

            (
                "BACKGROUND",
                (0, 0),
                (-1, 0),
                "#102039"
            ),

            (
                "ROWBACKGROUNDS",
                (0, 1),
                (-1, -1),
                ["#F1F5F9", "#FFFFFF"]
            ),

            (
                "VALIGN",
                (0, 0),
                (-1, -1),
                "TOP"
            ),

            (
                "PADDING",
                (0, 0),
                (-1, -1),
                5
            )
        ]
    )


    # ==========================================
    # GENERACIÓN DEL DOCUMENTO
    # ==========================================

    contenido = (

        [tabla]

        if filas

        else [
            celda(
                "Sin registros para estos filtros."
            )
        ]
    )

    doc.build(

        contenido,

        onFirstPage=pagina,

        onLaterPages=pagina
    )

    salida.seek(0)

    return salida