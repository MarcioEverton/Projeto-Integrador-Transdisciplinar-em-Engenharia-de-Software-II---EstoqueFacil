"""Regras de negócio do controle de estoque."""
from decimal import Decimal

from ..extensions import db
from ..models import Categoria, Movimentacao, Produto, TipoMovimentacao
from . import LIMITE_QUANTIDADE, ErroDeNegocio


def registrar_movimentacao(produto, usuario, tipo, quantidade, observacao=None):
    """Registra uma entrada ou saída e atualiza a quantidade do produto na mesma transação.

    Regras:
    - o tipo deve ser ENTRADA ou SAIDA;
    - a quantidade deve ser um inteiro maior que zero;
    - uma saída não pode deixar o estoque negativo;
    - uma entrada não pode passar o estoque de LIMITE_QUANTIDADE unidades.
    """
    if produto is None:
        raise ErroDeNegocio("Selecione um produto válido.")

    tipo = (tipo or "").strip().upper()
    if tipo not in TipoMovimentacao.TODOS:
        raise ErroDeNegocio("Tipo de movimentação inválido. Escolha entrada ou saída.")

    try:
        quantidade = int(str(quantidade).strip())
    except (TypeError, ValueError):
        raise ErroDeNegocio("A quantidade deve ser um número inteiro.") from None
    if quantidade <= 0:
        raise ErroDeNegocio("A quantidade deve ser maior que zero.")

    observacao = (observacao or "").strip() or None
    if observacao and len(observacao) > 255:
        raise ErroDeNegocio("A observação deve ter no máximo 255 caracteres.")

    if tipo == TipoMovimentacao.SAIDA:
        if quantidade > produto.quantidade:
            raise ErroDeNegocio(
                f"Estoque insuficiente para \"{produto.nome}\". "
                f"Disponível: {produto.quantidade}, solicitado: {quantidade}."
            )
        produto.quantidade -= quantidade
    else:
        if produto.quantidade + quantidade > LIMITE_QUANTIDADE:
            raise ErroDeNegocio(
                f"Quantidade muito alta: o estoque de \"{produto.nome}\" ficaria acima do limite "
                f"de {LIMITE_QUANTIDADE:,} unidades.".replace(",", ".")
            )
        produto.quantidade += quantidade

    movimentacao = Movimentacao(
        produto=produto, usuario=usuario, tipo=tipo, quantidade=quantidade, observacao=observacao
    )
    db.session.add(movimentacao)
    try:
        db.session.commit()
    except Exception:
        db.session.rollback()
        raise
    return movimentacao


def excluir_categoria(categoria):
    if categoria.produtos:
        raise ErroDeNegocio(
            f"Não é possível excluir a categoria \"{categoria.nome}\" porque ela possui "
            f"{len(categoria.produtos)} produto(s). Mova ou exclua os produtos primeiro."
        )
    db.session.delete(categoria)
    db.session.commit()


def excluir_produto(produto):
    if produto.movimentacoes:
        raise ErroDeNegocio(
            f"Não é possível excluir \"{produto.nome}\" porque ele possui movimentações registradas. "
            "O histórico precisa ser preservado."
        )
    db.session.delete(produto)
    db.session.commit()


def resumo_do_painel():
    produtos = db.session.execute(db.select(Produto)).scalars().all()
    estoque_baixo = sorted((p for p in produtos if p.estoque_baixo), key=lambda p: p.quantidade)
    ultimas = db.session.execute(
        db.select(Movimentacao).order_by(Movimentacao.data_hora.desc(), Movimentacao.id.desc()).limit(5)
    ).scalars().all()
    return {
        "total_produtos": len(produtos),
        "total_categorias": db.session.scalar(db.select(db.func.count(Categoria.id))),
        "total_itens": sum(p.quantidade for p in produtos),
        "valor_total": sum((p.valor_em_estoque for p in produtos), Decimal("0")),
        "estoque_baixo": estoque_baixo,
        "ultimas_movimentacoes": ultimas,
    }
