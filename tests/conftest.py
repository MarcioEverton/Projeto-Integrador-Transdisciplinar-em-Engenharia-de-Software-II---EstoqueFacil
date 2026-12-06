"""Configuração compartilhada dos testes (fixtures do pytest)."""
from decimal import Decimal

import pytest

from app import create_app
from app.extensions import db
from app.models import Categoria, Produto, Usuario


@pytest.fixture
def app():
    app = create_app("teste")
    with app.app_context():
        yield app
        db.session.remove()
        db.drop_all()
        db.engine.dispose()


@pytest.fixture
def cliente(app):
    return app.test_client()


@pytest.fixture
def usuario(app):
    u = Usuario(nome="Maria Teste", email="maria@teste.com")
    u.definir_senha("senha123")
    db.session.add(u)
    db.session.commit()
    return u


@pytest.fixture
def cliente_logado(cliente, usuario):
    resposta = cliente.post("/login", data={"email": "maria@teste.com", "senha": "senha123"})
    assert resposta.status_code == 302
    return cliente


@pytest.fixture
def categoria(app):
    c = Categoria(nome="Bebidas", descricao="Refrigerantes e sucos")
    db.session.add(c)
    db.session.commit()
    return c


@pytest.fixture
def produto(app, categoria):
    p = Produto(codigo="BEB-001", nome="Refrigerante 2L", preco=Decimal("9.99"),
                quantidade=10, estoque_minimo=3, categoria=categoria)
    db.session.add(p)
    db.session.commit()
    return p
