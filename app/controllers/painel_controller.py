from flask import Blueprint, render_template
from flask_login import login_required

from ..services.estoque_service import resumo_do_painel

bp = Blueprint("painel", __name__)


@bp.route("/")
@login_required
def inicio():
    return render_template("painel.html", resumo=resumo_do_painel())
