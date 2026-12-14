/**
 * PREVEX
 * Gestión interactiva de accidentes e incidentes.
 */

const evento = document.querySelector(
    "#evento"
);

const mapa = JSON.parse(
    evento.dataset.mapa
);

const area = evento.elements.area_id;

const riesgo = evento.elements.riesgo_id;


function actualizarEvento() {

    // Filtrar riesgos según el área seleccionada

    for (const opcion of riesgo.options) {

        opcion.hidden = (

            opcion.value !== "0"

            && String(
                mapa[opcion.value]
            ) !== area.value
        );
    }

    // Limpiar asociaciones incompatibles

    if (riesgo.selectedOptions[0]?.hidden) {

        riesgo.value = "0";
    }

    // Contabilizar participantes

    const roles = evento.querySelectorAll(
        ".ev-persona select"
    );

    document.querySelector(
        "#cantidad"
    ).textContent = [

        ...roles

    ].filter(
        x => x.value
    ).length;
}


evento.addEventListener(
    "change",
    actualizarEvento
);

actualizarEvento();