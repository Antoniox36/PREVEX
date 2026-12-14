"use strict";

const PREVEX = {

    inicializar() {

        this.inicializarIconos();
        this.inicializarNotificaciones();
        this.inicializarTooltips();

    },

    inicializarIconos() {

        if (window.lucide) {

            lucide.createIcons();

        } else {

            console.warn(
                "PREVEX: Lucide Icons no está disponible."
            );
        }
    },

    inicializarTooltips() {

        if (!window.bootstrap) {
            return;
        }

        const elementos = document.querySelectorAll(
            '[data-bs-toggle="tooltip"]'
        );

        elementos.forEach(elemento => {

            bootstrap.Tooltip.getOrCreateInstance(
                elemento
            );

        });
    },

    inicializarNotificaciones() {

        const notificaciones = document.querySelectorAll(
            ".px-toast"
        );

        notificaciones.forEach(notificacion => {

            this.configurarNotificacion(notificacion);

        });
    },

    configurarNotificacion(elemento) {

        const botonCerrar = elemento.querySelector(
            "[data-close-toast]"
        );

        const cerrar = () => {

            if (!elemento.isConnected) {
                return;
            }

            elemento.classList.add("px-toast-exit");

            setTimeout(() => {

                elemento.remove();

            }, 220);
        };

        let temporizador = setTimeout(cerrar, 5000);

        elemento.addEventListener("mouseenter", () => {

            clearTimeout(temporizador);

        });

        elemento.addEventListener("mouseleave", () => {

            temporizador = setTimeout(cerrar, 2500);

        });

        if (botonCerrar) {

            botonCerrar.addEventListener("click", () => {

                clearTimeout(temporizador);
                cerrar();

            });

        }
    },

    notificar(mensaje, tipo = "info") {

        const contenedor = document.getElementById(
            "toast-container"
        );

        if (!contenedor) {
            return;
        }

        const iconos = {
            success: "circle-check",
            danger: "circle-alert",
            warning: "triangle-alert",
            info: "info"
        };

        if (!Object.hasOwn(iconos, tipo)) {
            tipo = "info";
        }

        const notificacion = document.createElement("div");

        notificacion.className = `px-toast px-toast-${tipo}`;

        notificacion.setAttribute("role", "status");

        const icono = document.createElement("i");

        icono.setAttribute(
            "data-lucide",
            iconos[tipo]
        );

        const texto = document.createElement("span");

        texto.className = "px-toast-message";
        texto.textContent = mensaje;

        const cerrar = document.createElement("button");

        cerrar.type = "button";
        cerrar.className = "px-icon-btn";

        cerrar.setAttribute("data-close-toast", "");
        cerrar.setAttribute("aria-label", "Cerrar notificación");

        const iconoCerrar = document.createElement("i");

        iconoCerrar.setAttribute("data-lucide", "x");

        cerrar.appendChild(iconoCerrar);

        notificacion.append(
            icono,
            texto,
            cerrar
        );

        contenedor.appendChild(notificacion);

        this.inicializarIconos();
        this.configurarNotificacion(notificacion);

    }
};

window.PREVEX = PREVEX;

document.addEventListener("DOMContentLoaded", () => {

    PREVEX.inicializar();

});