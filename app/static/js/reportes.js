// ==========================================
// PREVEX
// CENTRO DE REPORTES
// ==========================================

(() => {

    const f = document.querySelector(
        "#reportes"
    ).elements;


    const notas = {

        resumen:

            "Acumulado por área. Las medidas se cuentan en el área de origen.",

        personal:

            "Directorio actual de empleados activos e inactivos.",

        inventario:

            "Existencias actuales de toda la empresa.",

        riesgos:

            "Fecha de identificación del riesgo.",

        incidentes:

            "Fecha en que ocurrió el evento.",

        entregas:

            "Fecha de entrega y área actual del empleado.",

        inspecciones:

            "Fecha programada de la inspección.",

        medidas:

            "Fecha de asignación y área de origen de la medida."

    };


    function actualizar() {

        const t = f.tipo.value;


        const fijo = [

            "resumen",

            "personal",

            "inventario"

        ].includes(t);


        f.desde.disabled = fijo;

        f.hasta.disabled = fijo;


        f.area.disabled = (

            t === "inventario"

        );


        if (f.area.disabled) {

            f.area.value = "0";

        }


        document.querySelector(
            "#alcance"
        ).textContent = (

            notas[t]

            +

            (
                fijo

                ? ""

                : " Las fechas son opcionales e incluyen ambos días."
            )

        );

    }


    f.tipo.addEventListener(

        "change",

        actualizar

    );


    actualizar();

})();