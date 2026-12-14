from io import BytesIO

from datetime import (
    date,
    datetime
)

from openpyxl import Workbook

from openpyxl.styles import (
    Alignment,
    Font,
    PatternFill
)

from openpyxl.utils import get_column_letter


def excel(info, columnas, filas):

    salida = BytesIO()

    libro = Workbook()

    hoja = libro.active

    hoja.title = "PREVEX"

    hoja.freeze_panes = "A6"


    # ==========================================
    # INFORMACIÓN EMPRESARIAL
    # ==========================================

    for n, texto in enumerate(info, 1):

        hoja.merge_cells(

            start_row=n,

            start_column=1,

            end_row=n,

            end_column=len(columnas)
        )

        c = hoja.cell(
            n,
            1,
            texto
        )

        c.data_type = "s"

        c.font = Font(

            bold=n <= 2,

            color=(

                "BC4600"

                if n == 2

                else "102039"
            )
        )


    # ==========================================
    # ENCABEZADOS
    # ==========================================

    hoja.append(columnas)

    for c in hoja[5]:

        c.font = Font(

            bold=True,

            color="FFFFFF"
        )

        c.fill = PatternFill(

            "solid",

            fgColor="102039"
        )


    # ==========================================
    # REGISTROS
    # ==========================================

    for fila in filas:

        hoja.append(fila)

        for c in hoja[hoja.max_row]:

            if isinstance(c.value, str):

                c.data_type = "s"

            elif isinstance(c.value, datetime):

                c.number_format = "dd/mm/yyyy hh:mm"

            elif isinstance(c.value, date):

                c.number_format = "dd/mm/yyyy"


            c.alignment = Alignment(

                vertical="top",

                wrap_text=True
            )


    # ==========================================
    # ANCHO AUTOMÁTICO
    # ==========================================

    for j, col in enumerate(columnas, 1):

        ancho = max(

            [
                18,
                len(col) + 6
            ]

            + [

                len(str(f[j - 1])) + 3

                for f in filas
            ]
        )

        letra = get_column_letter(j)

        hoja.column_dimensions[letra].width = min(

            ancho,

            52
        )


    # ==========================================
    # FILTROS
    # ==========================================

    if filas:

        fin = hoja.max_row - int(

            columnas[0] == "Área"

            and filas[-1][0] == "Total"
        )

        ultima = get_column_letter(
            len(columnas)
        )

        hoja.auto_filter.ref = (

            f"A5:{ultima}{fin}"
        )

    else:

        hoja["A6"] = "Sin registros"


    libro.save(salida)

    salida.seek(0)

    return salida