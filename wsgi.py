"""Ponto de entrada para servidores WSGI em produção (ex.: PythonAnywhere)."""
import os

os.environ.setdefault("APP_CONFIG", "producao")

from app import create_app  # noqa: E402

application = create_app()
app = application
