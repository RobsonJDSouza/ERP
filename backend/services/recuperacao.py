from flask import current_app, url_for
from itsdangerous import URLSafeTimedSerializer, BadSignature
from sqlalchemy import func

from database import db
from models.usuarios import Usuario
from services.email_service import enviar_email
from services.usuarios import alterar_senha

SALT = "recuperacao-senha"


def _serializer():
    return URLSafeTimedSerializer(current_app.config["SECRET_KEY"])


def gerar_token(usuario):
    # O trecho final do hash da senha invalida o link depois do uso.
    return _serializer().dumps({"id": usuario.id, "h": usuario.senha[-12:]}, salt=SALT)


def usuario_do_token(token, validade_segundos=3600):
    try:
        dados = _serializer().loads(token, salt=SALT, max_age=validade_segundos)
    except BadSignature:
        return None
    usuario = db.session.get(Usuario, dados.get("id"))
    if not usuario or usuario.excluido or usuario.senha[-12:] != dados.get("h"):
        return None
    return usuario


def solicitar_recuperacao(email):
    usuario = Usuario.query.filter(
        func.lower(Usuario.email) == email.lower(), Usuario.excluido == 0
    ).first()
    if not usuario:
        return  # não revela se o e-mail existe

    link = url_for("auth.nova_senha", token=gerar_token(usuario), _external=True)
    mensagem = (
        f"Olá, {usuario.nome}!\n\n"
        f"Recebemos um pedido para redefinir a sua senha.\n"
        f"Use o link abaixo (válido por 1 hora):\n{link}\n\n"
        f"Se não foi você, ignore este e-mail."
    )
    enviar_email(usuario.email, "Recuperação de senha", mensagem)


def redefinir_senha(usuario, nova_senha):
    alterar_senha(usuario, nova_senha)