"""Configurações da aplicação para cada ambiente (desenvolvimento, teste e produção)."""
import os

BASE_DIR = os.path.abspath(os.path.dirname(os.path.dirname(__file__)))


class Config:
    SECRET_KEY = os.environ.get("SECRET_KEY", "chave-de-desenvolvimento-troque-em-producao")
    SQLALCHEMY_DATABASE_URI = os.environ.get(
        "DATABASE_URL", "sqlite:///" + os.path.join(BASE_DIR, "estoque.db")
    )
    SQLALCHEMY_TRACK_MODIFICATIONS = False
    CSRF_ENABLED = True
    ITENS_POR_PAGINA = 10


class DesenvolvimentoConfig(Config):
    DEBUG = True


class TesteConfig(Config):
    TESTING = True
    SQLALCHEMY_DATABASE_URI = "sqlite:///:memory:"
    CSRF_ENABLED = False


class ProducaoConfig(Config):
    DEBUG = False
    # O MySQL do PythonAnywhere encerra conexões ociosas após 300 segundos.
    SQLALCHEMY_ENGINE_OPTIONS = {"pool_recycle": 280, "pool_pre_ping": True}


config_por_nome = {
    "desenvolvimento": DesenvolvimentoConfig,
    "teste": TesteConfig,
    "producao": ProducaoConfig,
}
