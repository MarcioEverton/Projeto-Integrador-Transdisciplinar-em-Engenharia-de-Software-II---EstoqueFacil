from ..extensions import db
from ..utils import agora_utc


class TipoMovimentacao:
    ENTRADA = "ENTRADA"
    SAIDA = "SAIDA"
    TODOS = (ENTRADA, SAIDA)


class Movimentacao(db.Model):
    __tablename__ = "movimentacoes"
    __table_args__ = (
        db.CheckConstraint("quantidade > 0", name="ck_movimentacao_quantidade"),
        db.CheckConstraint("tipo IN ('ENTRADA', 'SAIDA')", name="ck_movimentacao_tipo"),
    )

    id = db.Column(db.Integer, primary_key=True)
    tipo = db.Column(db.String(7), nullable=False)
    quantidade = db.Column(db.Integer, nullable=False)
    observacao = db.Column(db.String(255))
    data_hora = db.Column(db.DateTime, nullable=False, default=agora_utc, index=True)
    produto_id = db.Column(db.Integer, db.ForeignKey("produtos.id"), nullable=False)
    usuario_id = db.Column(db.Integer, db.ForeignKey("usuarios.id"), nullable=False)

    produto = db.relationship("Produto", back_populates="movimentacoes")
    usuario = db.relationship("Usuario", back_populates="movimentacoes")

    @property
    def eh_entrada(self):
        return self.tipo == TipoMovimentacao.ENTRADA

    def __repr__(self):
        return f"<Movimentacao {self.tipo} {self.quantidade}>"
