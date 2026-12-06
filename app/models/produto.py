from decimal import Decimal

from ..extensions import db
from ..utils import agora_utc, normalizar_texto


class Produto(db.Model):
    __tablename__ = "produtos"
    __table_args__ = (
        db.CheckConstraint("quantidade >= 0", name="ck_produto_quantidade"),
        db.CheckConstraint("preco >= 0", name="ck_produto_preco"),
        db.CheckConstraint("estoque_minimo >= 0", name="ck_produto_estoque_minimo"),
    )

    id = db.Column(db.Integer, primary_key=True)
    codigo = db.Column(db.String(30), nullable=False, unique=True, index=True)
    nome = db.Column(db.String(120), nullable=False)
    descricao = db.Column(db.Text)
    preco = db.Column(db.Numeric(10, 2), nullable=False, default=Decimal("0.00"))
    quantidade = db.Column(db.Integer, nullable=False, default=0)
    estoque_minimo = db.Column(db.Integer, nullable=False, default=0)
    categoria_id = db.Column(db.Integer, db.ForeignKey("categorias.id"), nullable=False)
    # Nome e código sem acentos e em minúsculas. Serve para a busca ("agua" encontra "Água")
    # e para a ordem alfabética ("Água" fica antes de "Arroz", e não no fim da lista).
    texto_busca = db.Column(db.String(160), nullable=False, default="", index=True)
    criado_em = db.Column(db.DateTime, nullable=False, default=agora_utc)
    atualizado_em = db.Column(db.DateTime, nullable=False, default=agora_utc, onupdate=agora_utc)

    categoria = db.relationship("Categoria", back_populates="produtos")
    movimentacoes = db.relationship(
        "Movimentacao", back_populates="produto", order_by="Movimentacao.data_hora.desc()"
    )

    @property
    def estoque_baixo(self):
        """Verdadeiro quando a quantidade atual chegou ao estoque mínimo ou abaixo dele."""
        return (self.quantidade or 0) <= (self.estoque_minimo or 0)

    @property
    def valor_em_estoque(self):
        return Decimal(self.preco or 0) * (self.quantidade or 0)

    def atualizar_texto_busca(self):
        self.texto_busca = normalizar_texto(f"{self.nome or ''} {self.codigo or ''}")

    def __repr__(self):
        return f"<Produto {self.codigo} - {self.nome}>"


@db.event.listens_for(Produto, "before_insert")
@db.event.listens_for(Produto, "before_update")
def _preencher_texto_busca(mapper, conexao, produto):
    produto.atualizar_texto_busca()
