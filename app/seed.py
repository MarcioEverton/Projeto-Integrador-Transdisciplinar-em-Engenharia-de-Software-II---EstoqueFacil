"""Comando para popular o banco com dados de demonstração.

Uso:  flask --app run popular-banco
"""
from decimal import Decimal

import click

from .extensions import db
from .models import Categoria, Produto, Usuario

USUARIO_DEMO = {"nome": "Usuário Demonstração", "email": "demo@estoquefacil.com", "senha": "demo123"}

CATEGORIAS = [
    ("Bebidas", "Refrigerantes, sucos e águas"),
    ("Mercearia", "Alimentos não perecíveis"),
    ("Limpeza", "Produtos de limpeza doméstica"),
    ("Higiene", "Produtos de higiene pessoal"),
]

PRODUTOS = [
    # código, nome, categoria, preço, quantidade inicial, estoque mínimo
    ("BEB-001", "Refrigerante Cola 2L", "Bebidas", "9.99", 40, 10),
    ("BEB-002", "Água Mineral 500ml", "Bebidas", "2.50", 8, 24),
    ("BEB-003", "Suco de Uva 1L", "Bebidas", "7.90", 15, 5),
    ("MER-001", "Arroz Branco 5kg", "Mercearia", "27.90", 20, 6),
    ("MER-002", "Feijão Carioca 1kg", "Mercearia", "8.49", 4, 10),
    ("MER-003", "Café Torrado 500g", "Mercearia", "18.90", 12, 5),
    ("LIM-001", "Detergente Neutro 500ml", "Limpeza", "2.99", 30, 12),
    ("LIM-002", "Água Sanitária 1L", "Limpeza", "4.59", 0, 6),
    ("HIG-001", "Sabonete 90g", "Higiene", "2.29", 50, 15),
    ("HIG-002", "Creme Dental 90g", "Higiene", "4.99", 18, 8),
]


def popular_banco():
    """Insere os dados de demonstração. Não duplica se já existirem."""
    from .services.estoque_service import registrar_movimentacao

    usuario = db.session.execute(db.select(Usuario).filter_by(email=USUARIO_DEMO["email"])).scalar()
    if usuario is None:
        usuario = Usuario(nome=USUARIO_DEMO["nome"], email=USUARIO_DEMO["email"])
        usuario.definir_senha(USUARIO_DEMO["senha"])
        db.session.add(usuario)

    categorias = {}
    for nome, descricao in CATEGORIAS:
        categoria = db.session.execute(db.select(Categoria).filter_by(nome=nome)).scalar()
        if categoria is None:
            categoria = Categoria(nome=nome, descricao=descricao)
            db.session.add(categoria)
        categorias[nome] = categoria
    db.session.commit()

    for codigo, nome, categoria, preco, quantidade, minimo in PRODUTOS:
        if db.session.execute(db.select(Produto).filter_by(codigo=codigo)).scalar():
            continue
        produto = Produto(codigo=codigo, nome=nome, categoria=categorias[categoria],
                          preco=Decimal(preco), quantidade=0, estoque_minimo=minimo)
        db.session.add(produto)
        db.session.commit()
        if quantidade:
            registrar_movimentacao(produto, usuario, "ENTRADA", quantidade, "Estoque inicial")


def registrar_comandos(app):
    @app.cli.command("popular-banco")
    def comando_popular_banco():
        """Cria o usuário de demonstração, categorias e produtos de exemplo."""
        popular_banco()
        click.echo(f"Banco populado. Login: {USUARIO_DEMO['email']} / senha: {USUARIO_DEMO['senha']}")
