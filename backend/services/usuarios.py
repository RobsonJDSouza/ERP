import re
from werkzeug.security import generate_password_hash, check_password_hash
from database import db
from models.usuarios import Usuario

PERFIS = ("admin", "estoquista", "consulta")


def validar_senha(senha):
    if not senha or len(senha) < 8:
        raise ValueError("A senha deve ter pelo menos 8 caracteres.")


def _validar_email(email):
    email = (email or "").strip()
    if not email:
        return None
    if not re.match(r"^[^@\s]+@[^@\s]+\.[^@\s]+$", email):
        raise ValueError("E-mail inválido.")
    return email


def usuario_para_dict(u):
    return {
        "id": u.id,
        "nome": u.nome,
        "login": u.login,
        "email": u.email,
        "perfil": u.perfil,
        "data_cadastro": u.data_cadastro.isoformat() if u.data_cadastro else None,
    }


def listar_usuarios():
    return Usuario.query.filter_by(excluido=0).order_by(Usuario.nome).all()


def cadastrar_usuario(nome, login, senha, perfil, email=None):
    nome = (nome or "").strip()
    login = (login or "").strip()
    if not nome or not login:
        raise ValueError("Informe nome e login.")
    if perfil not in PERFIS:
        raise ValueError(f"Perfil inválido. Use: {', '.join(PERFIS)}.")
    validar_senha(senha)
    email = _validar_email(email)

    if Usuario.query.filter_by(login=login).first():
        raise ValueError("Login já cadastrado.")

    usuario = Usuario(
        nome=nome,
        login=login,
        senha=generate_password_hash(senha),
        perfil=perfil,
        email=email,
    )
    db.session.add(usuario)
    db.session.commit()
    return usuario


def autenticar_usuario(login, senha):
    usuario = Usuario.query.filter_by(login=login, excluido=0).first()
    if usuario and check_password_hash(usuario.senha, senha):
        return usuario
    return None


def atualizar_usuario(usuario, dados, eh_o_proprio=False):
    if "nome" in dados:
        nome = (dados["nome"] or "").strip()
        if not nome:
            raise ValueError("Nome não pode ficar vazio.")
        usuario.nome = nome
    if "email" in dados:
        usuario.email = _validar_email(dados["email"])
    if "perfil" in dados:
        if dados["perfil"] not in PERFIS:
            raise ValueError(f"Perfil inválido. Use: {', '.join(PERFIS)}.")
        if eh_o_proprio and dados["perfil"] != usuario.perfil:
            raise ValueError("Você não pode alterar o seu próprio perfil.")
        usuario.perfil = dados["perfil"]
    db.session.commit()
    return usuario


def alterar_senha(usuario, nova_senha):
    validar_senha(nova_senha)
    usuario.senha = generate_password_hash(nova_senha)
    db.session.commit()


def excluir_usuario(usuario):
    usuario.excluido = 1
    db.session.commit()