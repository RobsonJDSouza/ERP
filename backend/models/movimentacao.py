from database import db


class Movimentacao(db.Model):
    __tablename__ = "movimentacoes_estoque"

    id = db.Column(db.Integer, primary_key=True)
    produto_id = db.Column(db.Integer, db.ForeignKey("produtos.id"), nullable=False)
    usuario_id = db.Column(db.Integer, db.ForeignKey("usuarios.id"), nullable=False)
    tipo = db.Column(db.String(10), nullable=False)  # entrada | saida | ajuste
    quantidade = db.Column(db.Numeric(12, 3), nullable=False)
    saldo_anterior = db.Column(db.Numeric(12, 3), nullable=False)
    saldo_apos = db.Column(db.Numeric(12, 3), nullable=False)
    motivo = db.Column(db.String(255))
    data = db.Column(db.DateTime, server_default=db.func.now())

    produto = db.relationship("Produto")
    usuario = db.relationship("Usuario")

    def to_dict(self):
        return {
            "id": self.id,
            "produto_id": self.produto_id,
            "produto_codigo": self.produto.codigo if self.produto else None,
            "produto_nome": self.produto.nome if self.produto else None,
            "usuario": self.usuario.nome if self.usuario else None,
            "tipo": self.tipo,
            "quantidade": float(self.quantidade),
            "saldo_anterior": float(self.saldo_anterior),
            "saldo_apos": float(self.saldo_apos),
            "motivo": self.motivo,
            "data": self.data.isoformat() if self.data else None,
        }