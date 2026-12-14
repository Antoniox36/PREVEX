from flask import (
    Blueprint,
    render_template
)

from flask_login import login_required

from app.extensions import db
from app.models import Empresa

from app.services.dashboard_service import panel


dashboard_bp = Blueprint(
    "dashboard",
    __name__,
    url_prefix="/dashboard"
)


@dashboard_bp.get("")
@login_required
def index():

    empresa = db.session.get(Empresa, 1)

    indicadores = panel()

    return render_template(
        "dashboard/index.html",
        empresa=empresa,
        datos=indicadores
    )