/**
 * PREVEX
 * Estadísticas y visualización del dashboard.
 */

(() => {

    "use strict";

    if (!window.Chart) {
        console.warn("Chart.js no está disponible.");
        return;
    }

    const colores = [
        "#16A34A",
        "#EAB308",
        "#F97316",
        "#DC2626"
    ];

    const reducirMovimiento = window.matchMedia(
        "(prefers-reduced-motion: reduce)"
    ).matches;

    Chart.defaults.font.family =
        "Inter, Arial, sans-serif";

    Chart.defaults.color = "#64748B";

    const graficas = document.querySelectorAll(
        "canvas[data-chart]"
    );

    graficas.forEach((canvas) => {

        const esBarra = canvas.dataset.chart === "area";

        const filas = JSON.parse(
            canvas.dataset.rows
        );

        const contenedor = canvas.parentElement;

        contenedor.hidden = false;

        if (esBarra) {

            contenedor.style.height =
                Math.max(250, filas.length * 35) + "px";
        }

        const opciones = {

            responsive: true,

            maintainAspectRatio: false,

            animation: reducirMovimiento
                ? false
                : {
                    duration: 800,
                    easing: "easeOutQuart"
                },

            plugins: {

                legend: {

                    display: !esBarra,

                    position: "bottom",

                    onClick: () => {},

                    labels: {

                        usePointStyle: true,

                        pointStyle: "circle",

                        boxWidth: 10,

                        padding: 18,

                        font: {
                            size: 12,
                            weight: 500
                        }
                    }
                },

                tooltip: {

                    backgroundColor: "#0F1C31",

                    titleColor: "#FFFFFF",

                    bodyColor: "#FFFFFF",

                    padding: 14,

                    cornerRadius: 10,

                    displayColors: true,

                    callbacks: {

                        label(context) {

                            const valor = context.raw;

                            return (
                                " " +
                                valor +
                                (valor === 1
                                    ? " riesgo"
                                    : " riesgos")
                            );
                        }
                    }
                }
            }
        };

        if (esBarra) {

            opciones.indexAxis = "y";

            opciones.scales = {

                x: {

                    beginAtZero: true,

                    suggestedMax: 3,

                    ticks: {
                        precision: 0,
                        stepSize: 1
                    },

                    grid: {
                        color: "#E9EEF4"
                    },

                    border: {
                        display: false
                    }
                },

                y: {

                    grid: {
                        display: false
                    },

                    border: {
                        display: false
                    },

                    ticks: {

                        autoSkip: false,

                        color: "#334155",

                        font: {
                            size: 12,
                            weight: 500
                        }
                    }
                }
            };

        } else {

            opciones.cutout = "70%";

        }

        try {

            new Chart(canvas, {

                type: esBarra
                    ? "bar"
                    : "doughnut",

                data: {

                    labels: filas.map(
                        ([nombre, cantidad]) =>
                            esBarra
                                ? nombre
                                : nombre + " · " + cantidad
                    ),

                    datasets: [{

                        label: "Riesgos",

                        data: filas.map(
                            fila => fila[1]
                        ),

                        backgroundColor: esBarra
                            ? "#EA650C"
                            : colores,

                        hoverBackgroundColor: esBarra
                            ? "#C2410C"
                            : colores,

                        borderColor: "#FFFFFF",

                        borderWidth: esBarra ? 0 : 3,

                        borderRadius: 6,

                        maxBarThickness: 20,

                        hoverOffset: 8
                    }]
                },

                options: opciones
            });

            const cifras = contenedor.nextElementSibling;

            if (cifras) {
                cifras.open = false;
            }

        } catch (error) {

            contenedor.hidden = true;

            console.error(
                "Error al generar la gráfica:",
                error
            );
        }
    });

})();