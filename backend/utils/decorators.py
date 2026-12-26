from functools import wraps
from flask import session, jsonify, redirect, request, g

from database import db
from models.usuarios import Usuario


def _carregar_usuario():
    uid = session.get("usuario_id")
    if not uid:
        return None
    usuario = db.session.get(Usuario, uid)
    if not usuario or usuario.excluido:
        session.clear()
        return None
    g.usuario = usuario
    return usuario


def _nao_autenticado():
    if request.path.startswith("/api/"):
        return jsonify(erro="Não autenticado."), 401
    return redirect("/")


def login_obrigatorio(f):
    @wraps(f)
    def wrapper(*args, **kwargs):
        if not _carregar_usuario():
            return _nao_autenticado()
        return f(*args, **kwargs)
    return wrapper


def perfil_obrigatorio(*perfis):
    def decorador(f):
        @wraps(f)
        def wrapper(*args, **kwargs):
            usuario = _carregar_usuario()
            if not usuario:
                return _nao_autenticado()
            if usuario.perfil not in perfis:
                return jsonify(erro="Sem permissão."), 403
            return f(*args, **kwargs)
        return wrapper
    return decorador