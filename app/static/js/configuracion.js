// ==========================================
// PREVEX
// CONFIGURACIÓN
// ==========================================

(() => {

    const buscar = document.querySelector(
        "#buscar-cuenta"
    );


    buscar?.addEventListener("input", () => {

        const filas = [

            ...document.querySelectorAll(
                ".cfg-fila"
            )

        ];


        const texto = buscar.value
            .trim()
            .toLowerCase();


        filas.forEach(f => {

            f.hidden = !f.firstElementChild
                .textContent
                .toLowerCase()
                .includes(texto);

        });


        document.querySelector(
            "#sin-cuentas"
        ).hidden = filas.some(

            f => !f.hidden

        );

    });

})();