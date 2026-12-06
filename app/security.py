"""Proteção contra CSRF (Cross-Site Request Forgery) para todos os formulários POST."""
import secrets

from flask import abort, request, session


def gerar_token_csrf():
    if "_csrf_token" not in session:
        session["_csrf_token"] = secrets.token_hex(16)
    return session["_csrf_token"]


def init_csrf(app):
    app.jinja_env.globals["csrf_token"] = gerar_token_csrf

    @app.before_request
    def verificar_token_csrf():
        if not app.config.get("CSRF_ENABLED", True) or request.method != "POST":
            return
        token_sessao = session.get("_csrf_token")
        token_form = request.form.get("_csrf_token", "")
        if not token_sessao or not secrets.compare_digest(token_sessao, token_form):
            abort(400, description="Token de segurança inválido. Recarregue a página e tente novamente.")
