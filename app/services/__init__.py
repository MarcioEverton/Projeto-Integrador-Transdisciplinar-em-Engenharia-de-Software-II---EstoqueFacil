"""Regras de negócio e validações, separadas dos controllers para facilitar os testes."""

# Maior quantidade aceita em estoque, estoque mínimo ou movimentação. Fica bem abaixo do
# limite da coluna INT do MySQL (2.147.483.647), que causaria erro 500 se fosse ultrapassado.
LIMITE_QUANTIDADE = 1_000_000


class ErroDeNegocio(Exception):
    """Erro causado por uma regra de negócio violada. A mensagem é exibida ao usuário."""
