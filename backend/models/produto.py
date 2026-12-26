from decimal import Decimal
from database import db


class Produto(db.Model):
    __tablename__ = "produtos"

    id = db.Column(db.Integer, primary_key=True)
    codigo = db.Column(db.String(50), unique=True, nullable=False)
    nome = db.Column(db.String(150), nullable=False)
    descricao = db.Column(db.Text)
    categoria_id = db.Column(db.Integer, db.ForeignKey("categorias.id"))
    unidade = db.Column(db.String(10), nullable=False, default="un")
    preco_custo = db.Column(db.Numeric(12, 2), nullable=False, default=Decimal("0"))
    preco_venda = db.Column(db.Numeric(12, 2), nullable=False, default=Decimal("0"))
    quantidade_atual = db.Column(db.Numeric(12, 3), nullable=False, default=Decimal("0"))
    estoque_minimo = db.Column(db.Numeric(12, 3), nullable=False, default=Decimal("0"))
    data_cadastro = db.Column(db.DateTime, server_default=db.func.now())
    excluido = db.Column(db.Integer, default=0)

    categoria = db.relationship("Categoria")

    @property
    def abaixo_minimo(self):
        return self.estoque_minimo > 0 and self.quantidade_atual <= self.estoque_minimo

    def to_dict(self):
        return {
            "id": self.id,
            "codigo": self.codigo,
            "nome": self.nome,
            "descricao": self.descricao,
            "categoria_id": self.categoria_id,
            "categoria": self.categoria.nome if self.categoria else None,
            "unidade": self.unidade,
            "preco_custo": float(self.preco_custo),
            "preco_venda": float(self.preco_venda),
            "quantidade_atual": float(self.quantidade_atual),
            "estoque_minimo": float(self.estoque_minimo),
            "abaixo_minimo": self.abaixo_minimo,
        }