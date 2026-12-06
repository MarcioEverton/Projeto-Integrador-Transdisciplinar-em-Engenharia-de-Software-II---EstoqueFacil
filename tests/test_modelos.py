"""Testes unitários das classes de modelo."""
from decimal import Decimal

from app.models import Produto, Usuario


def test_senha_e_armazenada_com_hash_e_verificada():
    u = Usuario(nome="Ana", email="ana@x.com")
    u.definir_senha("minhasenha")
    assert u.senha_hash != "minhasenha"
    assert u.verificar_senha("minhasenha")
    assert not u.verificar_senha("outra")


def test_estoque_baixo_quando_quantidade_menor_ou_igual_ao_minimo():
    assert Produto(quantidade=2, estoque_minimo=5).estoque_baixo
    assert Produto(quantidade=5, estoque_minimo=5).estoque_baixo
    assert not Produto(quantidade=6, estoque_minimo=5).estoque_baixo


def test_valor_em_estoque_multiplica_preco_pela_quantidade():
    p = Produto(preco=Decimal("2.50"), quantidade=4)
    assert p.valor_em_estoque == Decimal("10.00")
