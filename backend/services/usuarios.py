from werkzeug.security import generate_password_hash, check_password_hash
from database import db
from models.usuarios import Usuario


def cadastrar_usuario(nome, login, senha, perfil, email=None):

    existente = Usuario.query.filter_by(login=login).first()

    if existente:
        raise ValueError("Login já cadastrado.")

    usuario = Usuario(
        nome=nome,
        login=login,
        senha=generate_password_hash(senha),
        perfil=perfil,
        email=email
    )

    db.session.add(usuario)
    db.session.commit()

    return usuario


def autenticar_usuario(login, senha):

    usuario = Usuario.query.filter_by(
        login=login,
        excluido=0
    ).first()

    if usuario and check_password_hash(usuario.senha, senha):
        return usuario

    return None