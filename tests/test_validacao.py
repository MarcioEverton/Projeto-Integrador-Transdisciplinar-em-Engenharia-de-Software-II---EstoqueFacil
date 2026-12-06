"""Testes unitários das validações de formulário."""
from decimal import Decimal

import pytest

from app.services.validacao import (
    converter_preco, validar_cadastro_usuario, validar_categoria, validar_produto,
)


@pytest.mark.parametrize("entrada, esperado", [
    ("12,50", Decimal("12.50")),
    ("12.5", Decimal("12.50")),
    ("1.234,56", Decimal("1234.56")),
    ("R$ 3,00", Decimal("3.00")),
    ("0", Decimal("0.00")),
])
def test_converter_preco_aceita_formatos_brasileiros(entrada, esperado):
    assert converter_preco(entrada) == esperado


@pytest.mark.parametrize("entrada, mensagem", [
    ("", "Informe o preço"),
    ("abc", "Preço inválido"),
    ("-1", "negativo"),
    ("100000000", "maior que o permitido"),
])
def test_converter_preco_rejeita_valores_invalidos(entrada, mensagem):
    with pytest.raises(ValueError, match=mensagem):
        converter_preco(entrada)


def _form_produto(**alteracoes):
    form = {"codigo": "beb-010", "nome": "Suco", "preco": "5,00", "estoque_minimo": "2", "categoria_id": "1"}
    form.update(alteracoes)
    return form


def test_produto_valido(categoria):
    dados, erros = validar_produto(_form_produto(categoria_id=str(categoria.id)))
    assert erros == []
    assert dados["codigo"] == "BEB-010"
    assert dados["preco"] == Decimal("5.00")


def test_produto_sem_campos_obrigatorios(categoria):
    _, erros = validar_produto({"codigo": "", "nome": "", "preco": "", "categoria_id": ""})
    assert "Informe o código do produto." in erros
    assert "Informe o nome do produto." in erros
    assert "Informe o preço." in erros
    assert "Selecione uma categoria válida." in erros


def test_produto_com_codigo_duplicado(produto, categoria):
    _, erros = validar_produto(_form_produto(codigo="beb-001", categoria_id=str(categoria.id)))
    assert "Já existe um produto com este código." in erros


def test_produto_pode_manter_o_proprio_codigo_ao_editar(produto, categoria):
    _, erros = validar_produto(_form_produto(codigo="BEB-001", categoria_id=str(categoria.id)),
                               produto_id=produto.id)
    assert erros == []


def test_produto_com_codigo_com_espaco(categoria):
    _, erros = validar_produto(_form_produto(codigo="BEB 01", categoria_id=str(categoria.id)))
    assert any("sem espaços" in e for e in erros)


def test_produto_com_estoque_minimo_negativo(categoria):
    _, erros = validar_produto(_form_produto(estoque_minimo="-1", categoria_id=str(categoria.id)))
    assert "Estoque mínimo não pode ser negativo." in erros


def test_produto_com_estoque_minimo_acima_do_limite(categoria):
    # Encontrado no teste do colega 5: 99999999999 passava e estouraria o INT do MySQL.
    _, erros = validar_produto(_form_produto(estoque_minimo="99999999999", categoria_id=str(categoria.id)))
    assert "Estoque mínimo deve ser no máximo 1.000.000." in erros
    _, erros = validar_produto(_form_produto(estoque_minimo="1000000", categoria_id=str(categoria.id)))
    assert erros == []


def test_categoria_duplicada_ignora_maiusculas(categoria):
    _, erros = validar_categoria({"nome": "BEBIDAS"})
    assert "Já existe uma categoria com este nome." in erros


def test_cadastro_usuario_invalido(usuario):
    _, erros = validar_cadastro_usuario({"nome": "Jo", "email": "maria@teste.com",
                                         "senha": "123", "confirmacao": "456"})
    assert len(erros) == 4


def test_cadastro_usuario_email_invalido(app):
    _, erros = validar_cadastro_usuario({"nome": "João", "email": "joao.com",
                                         "senha": "123456", "confirmacao": "123456"})
    assert erros == ["Informe um e-mail válido."]
