// ==========================================
// PREVEX
// INSPECCIONES Y MEDIDAS CORRECTIVAS
// ==========================================


const buscadorSeg = document.querySelector(
    "#buscar-seg"
);


buscadorSeg?.addEventListener("input", () => {

    const filas = [

        ...document.querySelectorAll(
            ".seg-fila"
        )

    ];

    const texto = buscadorSeg.value
        .trim()
        .toLowerCase();


    filas.forEach(f => {

        f.hidden = !f.textContent
            .toLowerCase()
            .includes(texto);

    });


    document.querySelector(
        "#sin-seg"
    ).hidden = (

        !filas.length ||

        filas.some(f => !f.hidden)

    );

});


// ==========================================
// CONFIRMAR CIERRE
// ==========================================


document.querySelector(
    "[data-cierre]"
)?.addEventListener("submit", e => {

    const confirmar = confirm(

        "¿Verificaste la solución y deseas cerrar la medida?"

    );

    if (!confirmar) {

        e.preventDefault();

    }

});