/**
 * PREVEX
 * Evaluación interactiva de riesgos laborales.
 */

(() => {

    "use strict";

    const probabilidad = document.getElementById(
        "probabilidad"
    );

    const severidad = document.getElementById(
        "severidad"
    );

    const resultado = document.getElementById(
        "risk-result"
    );

    const nivel = document.getElementById(
        "risk-level"
    );

    const puntuacion = document.getElementById(
        "risk-score"
    );

    const celdas = document.querySelectorAll(
        ".risk-cell"
    );

    if (
        !probabilidad ||
        !severidad ||
        !resultado
    ) {
        return;
    }

    function clasificar(valor) {

        if (valor <= 4) {

            return {
                nombre: "Bajo",
                clase: "risk-low"
            };
        }

        if (valor <= 9) {

            return {
                nombre: "Moderado",
                clase: "risk-moderate"
            };
        }

        if (valor <= 15) {

            return {
                nombre: "Alto",
                clase: "risk-high"
            };
        }

        return {
            nombre: "Crítico",
            clase: "risk-critical"
        };
    }

    function actualizarEvaluacion() {

        const p = Number(probabilidad.value);

        const s = Number(severidad.value);

        if (
            !Number.isInteger(p) ||
            !Number.isInteger(s) ||
            p < 1 || p > 5 ||
            s < 1 || s > 5
        ) {
            return;
        }

        const valor = p * s;

        const clasificacion = clasificar(valor);

        nivel.textContent = clasificacion.nombre;

        puntuacion.textContent = valor + "/25";

        resultado.classList.remove(
            "risk-low",
            "risk-moderate",
            "risk-high",
            "risk-critical"
        );

        resultado.classList.add(
            clasificacion.clase
        );

        celdas.forEach((celda) => {

            const seleccionada = (
                Number(celda.dataset.probabilidad) === p &&
                Number(celda.dataset.severidad) === s
            );

            celda.classList.toggle(
                "selected",
                seleccionada
            );

            celda.setAttribute(
                "aria-pressed",
                String(seleccionada)
            );
        });
    }

    probabilidad.addEventListener(
        "change",
        actualizarEvaluacion
    );

    severidad.addEventListener(
        "change",
        actualizarEvaluacion
    );

    celdas.forEach((celda) => {

        celda.addEventListener("click", () => {

            probabilidad.value =
                celda.dataset.probabilidad;

            severidad.value =
                celda.dataset.severidad;

            actualizarEvaluacion();
        });
    });

    actualizarEvaluacion();

})();