"""Camada Model do padrão MVC: classes persistentes mapeadas para tabelas."""
from .categoria import Categoria
from .movimentacao import Movimentacao, TipoMovimentacao
from .produto import Produto
from .usuario import Usuario

__all__ = ["Usuario", "Categoria", "Produto", "Movimentacao", "TipoMovimentacao"]
