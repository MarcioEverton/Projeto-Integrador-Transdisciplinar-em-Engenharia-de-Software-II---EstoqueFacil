from flask import Blueprint, current_app, flash, redirect, render_template, request, url_for
from flask_login import current_user, login_required

from ..extensions import db
from ..models import Movimentacao, Produto, TipoMovimentacao
from ..services import ErroDeNegocio
from ..services.estoque_service import registrar_movimentacao

bp = Blueprint("movimentacoes", __name__, url_prefix="/movimentacoes")


def _produtos():
    return db.session.execute(db.select(Produto).order_by(Produto.texto_busca)).scalars().all()


@bp.route("/")
@login_required
def listar():
    produto_id = request.args.get("produto", type=int)
    tipo = (request.args.get("tipo") or "").upper()
    pagina = request.args.get("pagina", 1, type=int)

    consulta = db.select(Movimentacao).order_by(Movimentacao.data_hora.desc(), Movimentacao.id.desc())
    if produto_id:
        consulta = consulta.where(Movimentacao.produto_id == produto_id)
    if tipo in TipoMovimentacao.TODOS:
        consulta = consulta.where(Movimentacao.tipo == tipo)
    else:
        tipo = ""

    paginacao = db.paginate(consulta, page=pagina, per_page=current_app.config["ITENS_POR_PAGINA"],
                            error_out=False)
    return render_template("movimentacoes/lista.html", paginacao=paginacao, produtos=_produtos(),
                           produto_id=produto_id, tipo=tipo)


@bp.route("/nova", methods=["GET", "POST"])
@login_required
def nova():
    produtos = _produtos()
    if not produtos:
        flash("Cadastre um produto antes de registrar movimentações.", "aviso")
        return redirect(url_for("produtos.novo"))

    if request.method == "POST":
        produto_id = request.form.get("produto_id", type=int)
        produto = db.session.get(Produto, produto_id) if produto_id else None
        try:
            mov = registrar_movimentacao(
                produto=produto,
                usuario=current_user,
                tipo=request.form.get("tipo"),
                quantidade=request.form.get("quantidade"),
                observacao=request.form.get("observacao"),
            )
        except ErroDeNegocio as erro:
            flash(str(erro), "erro")
            return render_template("movimentacoes/form.html", produtos=produtos, dados=request.form), 400
        acao = "Entrada" if mov.eh_entrada else "Saída"
        flash(f"{acao} de {mov.quantidade} unidade(s) de \"{mov.produto.nome}\" registrada. "
              f"Estoque atual: {mov.produto.quantidade}.", "sucesso")
        if mov.produto.estoque_baixo:
            flash(f"Atenção: \"{mov.produto.nome}\" está com estoque baixo.", "aviso")
        return redirect(url_for("movimentacoes.listar"))

    dados = {"produto_id": request.args.get("produto_id", ""), "tipo": request.args.get("tipo", "ENTRADA")}
    return render_template("movimentacoes/form.html", produtos=produtos, dados=dados)
