"use strict";

document.addEventListener("DOMContentLoaded", () => {

    const layout = document.getElementById(
        "app-layout"
    );

    const sidebar = document.getElementById(
        "sidebar"
    );

    const toggleButton = document.getElementById(
        "sidebar-toggle"
    );

    const closeButton = document.getElementById(
        "sidebar-mobile-close"
    );

    const overlay = document.getElementById(
        "sidebar-overlay"
    );

    if (!layout || !sidebar || !toggleButton) {
        return;
    }

    const storageKey = "prevex_sidebar_collapsed";

    const mobileQuery = window.matchMedia(
        "(max-width: 992px)"
    );

    // ==========================================
    // PREFERENCIA DEL MENÚ
    // ==========================================

    function leerPreferencia() {

        try {

            return localStorage.getItem(
                storageKey
            ) === "true";

        } catch {

            return false;

        }
    }

    function guardarPreferencia(estado) {

        try {

            localStorage.setItem(
                storageKey,
                String(estado)
            );

        } catch {

            console.warn(
                "PREVEX: No se pudo guardar la preferencia."
            );

        }
    }

    // ==========================================
    // ACTUALIZAR ACCESIBILIDAD
    // ==========================================

    function actualizarEstado() {

        const movil = mobileQuery.matches;

        const abierto = layout.classList.contains(
            "sidebar-open"
        );

        const plegado = layout.classList.contains(
            "sidebar-collapsed"
        );

        const expandido = movil
            ? abierto
            : !plegado;

        toggleButton.setAttribute(
            "aria-expanded",
            String(expandido)
        );

        toggleButton.setAttribute(
            "aria-label",
            expandido
                ? "Plegar menú lateral"
                : "Desplegar menú lateral"
        );

        sidebar.inert = movil && !abierto;

    }

    // ==========================================
    // ESCRITORIO
    // ==========================================

    function alternarEscritorio() {

        const plegado = layout.classList.toggle(
            "sidebar-collapsed"
        );

        guardarPreferencia(plegado);

        actualizarEstado();

    }

    // ==========================================
    // DISPOSITIVOS MÓVILES
    // ==========================================

    function abrirMovil() {

        layout.classList.add("sidebar-open");

        document.body.classList.add(
            "sidebar-mobile-open"
        );

        actualizarEstado();

        if (closeButton) {
            closeButton.focus();
        }

    }

    function cerrarMovil() {

        const estabaAbierto = layout.classList.contains(
            "sidebar-open"
        );

        layout.classList.remove("sidebar-open");

        document.body.classList.remove(
            "sidebar-mobile-open"
        );

        actualizarEstado();

        if (estabaAbierto) {
            toggleButton.focus();
        }

    }

    // ==========================================
    // INICIALIZACIÓN
    // ==========================================

    function configurarLayout() {

        cerrarMovil();

        if (mobileQuery.matches) {

            layout.classList.remove(
                "sidebar-collapsed"
            );

        } else {

            layout.classList.toggle(
                "sidebar-collapsed",
                leerPreferencia()
            );

        }

        actualizarEstado();

    }

    // ==========================================
    // EVENTOS
    // ==========================================

    toggleButton.addEventListener("click", () => {

        if (mobileQuery.matches) {

            if (layout.classList.contains("sidebar-open")) {

                cerrarMovil();

            } else {

                abrirMovil();

            }

        } else {

            alternarEscritorio();

        }

    });

    if (closeButton) {

        closeButton.addEventListener(
            "click",
            cerrarMovil
        );

    }

    if (overlay) {

        overlay.addEventListener(
            "click",
            cerrarMovil
        );

    }

    document.addEventListener("keydown", evento => {

        if (
            evento.key === "Escape" &&
            mobileQuery.matches
        ) {

            cerrarMovil();

        }

    });

    mobileQuery.addEventListener(
        "change",
        configurarLayout
    );

    configurarLayout();

});