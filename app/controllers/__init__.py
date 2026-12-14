from .auth_controller import auth_bp

from .dashboard_controller import dashboard_bp

from .riesgo_controller import riesgos_bp

from .organizacion_controller import organizacion_bp

from .empleado_controller import empleados_bp

from .incidente_controller import incidentes_bp

from .equipo_controller import equipos_bp

from .inspeccion_controller import inspecciones_bp

from .medida_controller import medidas_bp

from .reporte_controller import reportes_bp

from .configuracion_controller import configuracion_bp


def registrar_controladores(app):

    """Registra todos los Blueprints de PREVEX."""

    for bp in (

        auth_bp,

        dashboard_bp,

        riesgos_bp,

        organizacion_bp,

        empleados_bp,

        incidentes_bp,

        equipos_bp,

        inspecciones_bp,

        medidas_bp,

        reportes_bp,

        configuracion_bp

    ):

        app.register_blueprint(bp)