from database import db


class Categoria(db.Model):
    __tablename__ = "categorias"

    id = db.Column(db.Integer, primary_key=True)
    nome = db.Column(db.String(100), unique=True, nullable=False)
    excluido = db.Column(db.Integer, default=0)

    def to_dict(self):
        return {"id": self.id, "nome": self.nome}