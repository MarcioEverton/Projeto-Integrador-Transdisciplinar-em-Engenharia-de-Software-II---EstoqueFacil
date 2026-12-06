"""Validação dos dados enviados pelos formulários."""
import re
from decimal import Decimal, InvalidOperation

from ..extensions import db
from ..models import Categoria, Produto, Usuario
from . import LIMITE_QUANTIDADE

PRECO_MAXIMO = Decimal("99999999.99")
REGEX_EMAIL = re.compile(r"^[^@\s]+@[^@\s]+\.[^@\s]+$")
REGEX_CODIGO = re.compile(r"^[A-Za-z0-9\-_.]+$")


def _texto(form, campo):
    return (form.get(campo) or "").strip()


def converter_preco(valor):
    """Aceita '12,50', '12.50' e '1.234,56'. Retorna Decimal ou levanta ValueError."""
    texto = (valor or "").strip().replace("R$", "").replace(" ", "")
    if not texto:
        raise ValueError("Informe o preço.")
    if "," in texto:
        texto = texto.replace(".", "").replace(",", ".")
    try:
        preco = Decimal(texto).quantize(Decimal("0.01"))
    except InvalidOperation:
        raise ValueError("Preço inválido. Use o formato 12,50.") from None
    if preco < 0:
        raise ValueError("O preço não pode ser negativo.")
    if preco > PRECO_MAXIMO:
        raise ValueError("O preço é maior que o permitido.")
    return preco


def converter_inteiro_nao_negativo(valor, nome_campo):
    texto = (valor or "").strip()
    if not texto:
        return 0
    try:
        numero = int(texto)
    except ValueError:
        raise ValueError(f"{nome_campo} deve ser um número inteiro.") from None
    if numero < 0:
        raise ValueError(f"{nome_campo} não pode ser negativo.")
    if numero > LIMITE_QUANTIDADE:
        raise ValueError(f"{nome_campo} deve ser no máximo {LIMITE_QUANTIDADE:,}.".replace(",", "."))
    return numero


def validar_cadastro_usuario(form):
    erros = []
    nome = _texto(form, "nome")
    email = _texto(form, "email").lower()
    senha = form.get("senha") or ""
    confirmacao = form.get("confirmacao") or ""

    if len(nome) < 3:
        erros.append("O nome deve ter pelo menos 3 caracteres.")
    if not REGEX_EMAIL.match(email):
        erros.append("Informe um e-mail válido.")
    elif db.session.execute(db.select(Usuario).filter_by(email=email)).scalar():
        erros.append("Já existe uma conta com este e-mail.")
    if len(senha) < 6:
        erros.append("A senha deve ter pelo menos 6 caracteres.")
    if senha != confirmacao:
        erros.append("A confirmação de senha não confere.")
    return {"nome": nome, "email": email, "senha": senha}, erros


def validar_categoria(form, categoria_id=None):
    erros = []
    nome = _texto(form, "nome")
    descricao = _texto(form, "descricao")

    if not nome:
        erros.append("Informe o nome da categoria.")
    elif len(nome) > 60:
        erros.append("O nome da categoria deve ter no máximo 60 caracteres.")
    else:
        existente = db.session.execute(
            db.select(Categoria).where(db.func.lower(Categoria.nome) == nome.lower())
        ).scalar()
        if existente and existente.id != categoria_id:
            erros.append("Já existe uma categoria com este nome.")
    if len(descricao) > 255:
        erros.append("A descrição deve ter no máximo 255 caracteres.")
    return {"nome": nome, "descricao": descricao or None}, erros


def validar_produto(form, produto_id=None):
    erros = []
    dados = {
        "codigo": _texto(form, "codigo").upper(),
        "nome": _texto(form, "nome"),
        "descricao": _texto(form, "descricao") or None,
    }

    if not dados["codigo"]:
        erros.append("Informe o código do produto.")
    elif len(dados["codigo"]) > 30 or not REGEX_CODIGO.match(dados["codigo"]):
        erros.append("O código deve ter até 30 caracteres, sem espaços (letras, números, - _ .).")
    else:
        existente = db.session.execute(db.select(Produto).filter_by(codigo=dados["codigo"])).scalar()
        if existente and existente.id != produto_id:
            erros.append("Já existe um produto com este código.")

    if not dados["nome"]:
        erros.append("Informe o nome do produto.")
    elif len(dados["nome"]) > 120:
        erros.append("O nome deve ter no máximo 120 caracteres.")

    try:
        dados["preco"] = converter_preco(form.get("preco"))
    except ValueError as erro:
        erros.append(str(erro))

    try:
        dados["estoque_minimo"] = converter_inteiro_nao_negativo(form.get("estoque_minimo"), "Estoque mínimo")
    except ValueError as erro:
        erros.append(str(erro))

    categoria_id = _texto(form, "categoria_id")
    categoria = db.session.get(Categoria, int(categoria_id)) if categoria_id.isdigit() else None
    if categoria is None:
        erros.append("Selecione uma categoria válida.")
    else:
        dados["categoria_id"] = categoria.id

    return dados, erros
