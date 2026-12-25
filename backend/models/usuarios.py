from database import db


class Usuario(db.Model):

    __tablename__ = "usuarios"

    id = db.Column(db.Integer, primary_key=True)

    nome = db.Column(db.String(150), nullable=False)

    login = db.Column(db.String(100), unique=True, nullable=False)

    senha = db.Column(db.Text, nullable=False)

    perfil = db.Column(db.String(50), nullable=False)

    email = db.Column(db.String(150))

    data_cadastro = db.Column(
        db.DateTime,
        server_default=db.func.now()
    )

    excluido = db.Column(db.Integer, default=0)