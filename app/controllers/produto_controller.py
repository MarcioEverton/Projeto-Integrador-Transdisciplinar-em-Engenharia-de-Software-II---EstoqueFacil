from flask import Blueprint, current_app, flash, redirect, render_template, request, url_for
from flask_login import login_required

from ..extensions import db
from ..models import Categoria, Produto
from ..services import ErroDeNegocio
from ..services.estoque_service import excluir_produto
from ..services.validacao import validar_produto
from ..utils import normalizar_texto

bp = Blueprint("produtos", __name__, url_prefix="/produtos")


def _categorias():
    categorias = db.session.execute(db.select(Categoria)).scalars().all()
    return sorted(categorias, key=lambda c: normalizar_texto(c.nome))


@bp.route("/")
@login_required
def listar():
    busca = (request.args.get("busca") or "").strip()
    categoria_id = request.args.get("categoria", type=int)
    somente_baixo = request.args.get("estoque_baixo") == "1"
    pagina = request.args.get("pagina", 1, type=int)

    consulta = db.select(Produto).order_by(Produto.texto_busca)
    if busca:
        consulta = consulta.where(Produto.texto_busca.contains(normalizar_texto(busca), autoescape=True))
    if categoria_id:
        consulta = consulta.where(Produto.categoria_id == categoria_id)
    if somente_baixo:
        consulta = consulta.where(Produto.quantidade <= Produto.estoque_minimo)

    paginacao = db.paginate(consulta, page=pagina, per_page=current_app.config["ITENS_POR_PAGINA"],
                            error_out=False)
    return render_template("produtos/lista.html", paginacao=paginacao, busca=busca,
                           categoria_id=categoria_id, somente_baixo=somente_baixo,
                           categorias=_categorias())


@bp.route("/<int:produto_id>")
@login_required
def detalhar(produto_id):
    produto = db.get_or_404(Produto, produto_id)
    return render_template("produtos/detalhe.html", produto=produto)


@bp.route("/novo", methods=["GET", "POST"])
@login_required
def novo():
    categorias = _categorias()
    if not categorias:
        flash("Cadastre pelo menos uma categoria antes de cadastrar produtos.", "aviso")
        return redirect(url_for("categorias.nova"))

    if request.method == "POST":
        dados, erros = validar_produto(request.form)
        if erros:
            for erro in erros:
                flash(erro, "erro")
            return render_template("produtos/form.html", dados=request.form, produto=None,
                                   categorias=categorias), 400
        produto = Produto(**dados, quantidade=0)
        db.session.add(produto)
        db.session.commit()
        flash(f"Produto \"{produto.nome}\" cadastrado. Registre uma entrada para adicionar estoque.", "sucesso")
        return redirect(url_for("produtos.detalhar", produto_id=produto.id))

    return render_template("produtos/form.html", dados={}, produto=None, categorias=categorias)


@bp.route("/<int:produto_id>/editar", methods=["GET", "POST"])
@login_required
def editar(produto_id):
    produto = db.get_or_404(Produto, produto_id)
    categorias = _categorias()
    if request.method == "POST":
        dados, erros = validar_produto(request.form, produto_id=produto.id)
        if erros:
            for erro in erros:
                flash(erro, "erro")
            return render_template("produtos/form.html", dados=request.form, produto=produto,
                                   categorias=categorias), 400
        for campo, valor in dados.items():
            setattr(produto, campo, valor)
        db.session.commit()
        flash("Produto atualizado.", "sucesso")
        return redirect(url_for("produtos.detalhar", produto_id=produto.id))

    dados = {
        "codigo": produto.codigo,
        "nome": produto.nome,
        "descricao": produto.descricao or "",
        "preco": f"{produto.preco:.2f}".replace(".", ","),
        "estoque_minimo": produto.estoque_minimo,
        "categoria_id": str(produto.categoria_id),
    }
    return render_template("produtos/form.html", dados=dados, produto=produto, categorias=categorias)


@bp.route("/<int:produto_id>/excluir", methods=["POST"])
@login_required
def excluir(produto_id):
    produto = db.get_or_404(Produto, produto_id)
    try:
        excluir_produto(produto)
        flash("Produto excluído.", "sucesso")
        return redirect(url_for("produtos.listar"))
    except ErroDeNegocio as erro:
        flash(str(erro), "erro")
        return redirect(url_for("produtos.detalhar", produto_id=produto.id))
