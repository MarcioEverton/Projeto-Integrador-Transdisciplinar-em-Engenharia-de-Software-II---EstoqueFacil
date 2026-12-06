"""EstoqueFácil: sistema web de controle de estoque para pequenos comércios.

Arquitetura MVC:
- Model: app/models (classes SQLAlchemy mapeadas para tabelas)
- View: app/templates (páginas HTML com Jinja2) e app/static (CSS e JavaScript)
- Controller: app/controllers (rotas Flask que recebem a requisição e escolhem a view)
- Regras de negócio: app/services (usadas pelos controllers)
"""
import logging
import os

from flask import Flask, render_template

from .config import config_por_nome
from .extensions import db, login_manager
from .security import init_csrf
from .utils import formatar_data_hora, formatar_moeda


def create_app(nome_config=None):
    app = Flask(__name__)
    nome_config = nome_config or os.environ.get("APP_CONFIG", "desenvolvimento")
    app.config.from_object(config_por_nome[nome_config])

    db.init_app(app)
    login_manager.init_app(app)
    init_csrf(app)

    from .controllers.auth_controller import bp as auth_bp
    from .controllers.categoria_controller import bp as categoria_bp
    from .controllers.movimentacao_controller import bp as movimentacao_bp
    from .controllers.painel_controller import bp as painel_bp
    from .controllers.produto_controller import bp as produto_bp

    for blueprint in (auth_bp, painel_bp, categoria_bp, produto_bp, movimentacao_bp):
        app.register_blueprint(blueprint)

    app.add_template_filter(formatar_moeda, "moeda")
    app.add_template_filter(formatar_data_hora, "data_hora")

    _registrar_paginas_de_erro(app)

    from .seed import registrar_comandos
    registrar_comandos(app)

    with app.app_context():
        from . import models  # noqa: F401  garante que as tabelas sejam conhecidas
        db.create_all()

    return app


def _registrar_paginas_de_erro(app):
    @app.errorhandler(400)
    def requisicao_invalida(erro):
        return render_template("erros/erro.html", codigo=400, titulo="Requisição inválida",
                               mensagem=erro.description), 400

    @app.errorhandler(403)
    def acesso_negado(erro):
        return render_template("erros/erro.html", codigo=403, titulo="Acesso negado",
                               mensagem="Você não tem permissão para acessar esta página."), 403

    @app.errorhandler(404)
    def nao_encontrado(erro):
        return render_template("erros/erro.html", codigo=404, titulo="Página não encontrada",
                               mensagem="O endereço acessado não existe ou o registro foi removido."), 404

    @app.errorhandler(500)
    def erro_interno(erro):
        db.session.rollback()
        logging.getLogger(__name__).exception("Erro interno: %s", erro)
        return render_template("erros/erro.html", codigo=500, titulo="Erro interno",
                               mensagem="Ocorreu um erro inesperado. Tente novamente em instantes."), 500
