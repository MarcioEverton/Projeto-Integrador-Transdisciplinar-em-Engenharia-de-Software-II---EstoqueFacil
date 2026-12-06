from flask import Blueprint, flash, redirect, render_template, request, url_for
from flask_login import login_required

from ..extensions import db
from ..models import Categoria
from ..services import ErroDeNegocio
from ..services.estoque_service import excluir_categoria
from ..services.validacao import validar_categoria
from ..utils import normalizar_texto

bp = Blueprint("categorias", __name__, url_prefix="/categorias")


@bp.route("/")
@login_required
def listar():
    categorias = db.session.execute(db.select(Categoria)).scalars().all()
    # Ordena em Python sem acentos: no SQLite, "Água" ficaria depois de "Zinco".
    categorias.sort(key=lambda c: normalizar_texto(c.nome))
    return render_template("categorias/lista.html", categorias=categorias)


@bp.route("/nova", methods=["GET", "POST"])
@login_required
def nova():
    if request.method == "POST":
        dados, erros = validar_categoria(request.form)
        if erros:
            for erro in erros:
                flash(erro, "erro")
            return render_template("categorias/form.html", dados=dados, categoria=None), 400
        db.session.add(Categoria(**dados))
        db.session.commit()
        flash(f"Categoria \"{dados['nome']}\" cadastrada.", "sucesso")
        return redirect(url_for("categorias.listar"))
    return render_template("categorias/form.html", dados={}, categoria=None)


@bp.route("/<int:categoria_id>/editar", methods=["GET", "POST"])
@login_required
def editar(categoria_id):
    categoria = db.get_or_404(Categoria, categoria_id)
    if request.method == "POST":
        dados, erros = validar_categoria(request.form, categoria_id=categoria.id)
        if erros:
            for erro in erros:
                flash(erro, "erro")
            return render_template("categorias/form.html", dados=dados, categoria=categoria), 400
        categoria.nome = dados["nome"]
        categoria.descricao = dados["descricao"]
        db.session.commit()
        flash("Categoria atualizada.", "sucesso")
        return redirect(url_for("categorias.listar"))
    dados = {"nome": categoria.nome, "descricao": categoria.descricao or ""}
    return render_template("categorias/form.html", dados=dados, categoria=categoria)


@bp.route("/<int:categoria_id>/excluir", methods=["POST"])
@login_required
def excluir(categoria_id):
    categoria = db.get_or_404(Categoria, categoria_id)
    try:
        excluir_categoria(categoria)
        flash("Categoria excluída.", "sucesso")
    except ErroDeNegocio as erro:
        flash(str(erro), "erro")
    return redirect(url_for("categorias.listar"))
