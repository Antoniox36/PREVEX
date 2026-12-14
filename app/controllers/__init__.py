from app.controllers.auth_controller import (
    auth_bp
)

from app.controllers.dashboard_controller import (
    dashboard_bp
)

from app.controllers.riesgo_controller import (
    riesgos_bp
)

from app.controllers.organizacion_controller import (
    organizacion_bp
)

from app.controllers.empleado_controller import (
    empleados_bp
)

from app.controllers.incidente_controller import (
    incidentes_bp
)

from app.controllers.equipo_controller import (
    equipos_bp
)

from app.controllers.inspeccion_controller import (
    inspecciones_bp
)

from app.controllers.medida_controller import (
    medidas_bp
)

from app.controllers.reporte_controller import (
    reportes_bp
)


def registrar_controladores(app):

    """Registra todos los Blueprints de PREVEX."""

    app.register_blueprint(auth_bp)

    app.register_blueprint(dashboard_bp)

    app.register_blueprint(riesgos_bp)

    app.register_blueprint(organizacion_bp)

    app.register_blueprint(empleados_bp)

    app.register_blueprint(incidentes_bp)

    app.register_blueprint(equipos_bp)

    app.register_blueprint(inspecciones_bp)

    app.register_blueprint(medidas_bp)
    
    app.register_blueprint(reportes_bp)