"use strict";

document.addEventListener("DOMContentLoaded", () => {

    const formulario = document.getElementById(
        "login-form"
    );

    const password = document.getElementById(
        "password"
    );

    const togglePassword = document.getElementById(
        "toggle-password"
    );

    const botonIngreso = document.getElementById(
        "login-submit"
    );

    const textoBoton = document.getElementById(
        "login-button-text"
    );

    const spinner = document.getElementById(
        "login-spinner"
    );

    let procesando = false;

    // ==========================================
    // VISIBILIDAD DE LA CONTRASEÑA
    // ==========================================

    if (togglePassword && password) {

        togglePassword.addEventListener("click", () => {

            const mostrar = password.type === "password";

            password.type = mostrar
                ? "text"
                : "password";

            togglePassword.setAttribute(
                "aria-label",
                mostrar
                    ? "Ocultar contraseña"
                    : "Mostrar contraseña"
            );

            togglePassword.setAttribute(
                "aria-pressed",
                String(mostrar)
            );

            const icono = document.createElement("i");

            icono.setAttribute(
                "data-lucide",
                mostrar ? "eye-off" : "eye"
            );

            togglePassword.replaceChildren(icono);

            if (window.lucide) {
                lucide.createIcons();
            }

            password.focus();

        });

    }

    // ==========================================
    // PROCESAMIENTO DEL FORMULARIO
    // ==========================================

    if (formulario) {

        formulario.addEventListener("submit", evento => {

            if (procesando) {

                evento.preventDefault();

                return;
            }

            if (!formulario.checkValidity()) {

                evento.preventDefault();

                formulario.reportValidity();

                return;
            }

            procesando = true;

            botonIngreso.disabled = true;

            botonIngreso.setAttribute(
                "aria-busy",
                "true"
            );

            textoBoton.textContent = "Ingresando...";

            spinner.hidden = false;

        });

    }

    // ==========================================
    // RESTAURAR ESTADO DEL FORMULARIO
    // ==========================================

    window.addEventListener("pageshow", () => {

        procesando = false;

        if (botonIngreso) {

            botonIngreso.disabled = false;

            botonIngreso.removeAttribute(
                "aria-busy"
            );

            textoBoton.textContent = "Ingresar";

            spinner.hidden = true;
        }

    });

});