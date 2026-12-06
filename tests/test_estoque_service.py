"""Testes unitários das regras de negócio do estoque."""
from decimal import Decimal

import pytest

from app.extensions import db
from app.models import Movimentacao, Produto
from app.services import ErroDeNegocio
from app.services.estoque_service import (
    excluir_categoria, excluir_produto, registrar_movimentacao, resumo_do_painel,
)


def test_entrada_aumenta_o_estoque(produto, usuario):
    mov = registrar_movimentacao(produto, usuario, "ENTRADA", 5, "Compra")
    assert produto.quantidade == 15
    assert mov.id is not None
    assert mov.observacao == "Compra"


def test_saida_diminui_o_estoque(produto, usuario):
    registrar_movimentacao(produto, usuario, "saida", "4")
    assert produto.quantidade == 6


def test_saida_de_todo_o_estoque_e_permitida(produto, usuario):
    registrar_movimentacao(produto, usuario, "SAIDA", 10)
    assert produto.quantidade == 0


def test_saida_maior_que_estoque_e_bloqueada(produto, usuario):
    with pytest.raises(ErroDeNegocio, match="Estoque insuficiente"):
        registrar_movimentacao(produto, usuario, "SAIDA", 11)
    assert produto.quantidade == 10
    assert db.session.scalar(db.select(db.func.count(Movimentacao.id))) == 0


@pytest.mark.parametrize("quantidade", [0, -3, "abc", "", None, "2.5"])
def test_quantidade_invalida_e_rejeitada(produto, usuario, quantidade):
    with pytest.raises(ErroDeNegocio):
        registrar_movimentacao(produto, usuario, "ENTRADA", quantidade)
    assert produto.quantidade == 10


def test_entrada_que_passa_do_limite_e_bloqueada(produto, usuario):
    # Encontrado no teste do colega 5: uma entrada de 99999999999 era aceita.
    with pytest.raises(ErroDeNegocio, match="acima do limite de 1.000.000"):
        registrar_movimentacao(produto, usuario, "ENTRADA", 99999999999)
    with pytest.raises(ErroDeNegocio, match="acima do limite"):
        registrar_movimentacao(produto, usuario, "ENTRADA", 999_991)  # 10 + 999.991 = 1.000.001
    assert produto.quantidade == 10
    registrar_movimentacao(produto, usuario, "ENTRADA", 999_990)  # chega exatamente ao limite
    assert produto.quantidade == 1_000_000


def test_tipo_invalido_e_rejeitado(produto, usuario):
    with pytest.raises(ErroDeNegocio, match="Tipo de movimentação inválido"):
        registrar_movimentacao(produto, usuario, "TRANSFERENCIA", 1)


def test_produto_inexistente_e_rejeitado(usuario):
    with pytest.raises(ErroDeNegocio, match="produto válido"):
        registrar_movimentacao(None, usuario, "ENTRADA", 1)


def test_observacao_muito_longa_e_rejeitada(produto, usuario):
    with pytest.raises(ErroDeNegocio, match="255"):
        registrar_movimentacao(produto, usuario, "ENTRADA", 1, "x" * 256)


def test_nao_exclui_categoria_com_produtos(categoria, produto):
    with pytest.raises(ErroDeNegocio, match="possui 1 produto"):
        excluir_categoria(categoria)


def test_nao_exclui_produto_com_historico(produto, usuario):
    registrar_movimentacao(produto, usuario, "ENTRADA", 1)
    with pytest.raises(ErroDeNegocio, match="movimentações registradas"):
        excluir_produto(produto)


def test_exclui_produto_sem_historico(produto):
    excluir_produto(produto)
    assert db.session.get(Produto, produto.id) is None


def test_resumo_do_painel(produto, usuario, categoria):
    outro = Produto(codigo="BEB-002", nome="Água", preco=Decimal("2.00"), quantidade=1,
                    estoque_minimo=5, categoria=categoria)
    db.session.add(outro)
    db.session.commit()
    registrar_movimentacao(produto, usuario, "SAIDA", 2)

    resumo = resumo_do_painel()
    assert resumo["total_produtos"] == 2
    assert resumo["total_categorias"] == 1
    assert resumo["total_itens"] == 9
    assert resumo["valor_total"] == Decimal("9.99") * 8 + Decimal("2.00")
    assert [p.codigo for p in resumo["estoque_baixo"]] == ["BEB-002"]
    assert len(resumo["ultimas_movimentacoes"]) == 1
