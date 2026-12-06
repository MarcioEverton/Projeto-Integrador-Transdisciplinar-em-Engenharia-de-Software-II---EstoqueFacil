from urllib.parse import urlsplit

from flask import Blueprint, flash, redirect, render_template, request, url_for
from flask_login import current_user, login_required, login_user, logout_user

from ..extensions import db
from ..models import Usuario
from ..services.validacao import validar_cadastro_usuario

bp = Blueprint("auth", __name__)


def _destino_seguro(destino):
    """Evita redirecionar para outro site depois do login (open redirect)."""
    if destino and not urlsplit(destino).netloc and destino.startswith("/"):
        return destino
    return url_for("painel.inicio")


@bp.route("/login", methods=["GET", "POST"])
def login():
    if current_user.is_authenticated:
        return redirect(url_for("painel.inicio"))

    if request.method == "POST":
        email = (request.form.get("email") or "").strip().lower()
        senha = request.form.get("senha") or ""
        usuario = db.session.execute(db.select(Usuario).filter_by(email=email)).scalar()
        if usuario is None or not usuario.verificar_senha(senha):
            flash("E-mail ou senha incorretos.", "erro")
            return render_template("auth/login.html", email=email), 401
        login_user(usuario, remember=bool(request.form.get("lembrar")))
        flash(f"Bem-vindo(a), {usuario.nome}!", "sucesso")
        return redirect(_destino_seguro(request.args.get("next")))

    return render_template("auth/login.html", email="")


@bp.route("/cadastro", methods=["GET", "POST"])
def cadastro():
    if current_user.is_authenticated:
        return redirect(url_for("painel.inicio"))

    if request.method == "POST":
        dados, erros = validar_cadastro_usuario(request.form)
        if erros:
            for erro in erros:
                flash(erro, "erro")
            return render_template("auth/cadastro.html", dados=dados), 400
        usuario = Usuario(nome=dados["nome"], email=dados["email"])
        usuario.definir_senha(dados["senha"])
        db.session.add(usuario)
        db.session.commit()
        flash("Conta criada com sucesso. Faça login para continuar.", "sucesso")
        return redirect(url_for("auth.login"))

    return render_template("auth/cadastro.html", dados={})


@bp.route("/logout", methods=["POST"])
@login_required
def logout():
    logout_user()
    flash("Você saiu do sistema.", "info")
    return redirect(url_for("auth.login"))
