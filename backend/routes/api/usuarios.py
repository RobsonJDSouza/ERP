from flask import Blueprint, request, jsonify, g
from werkzeug.security import check_password_hash

from database import db
from models.usuarios import Usuario
from services.usuarios import (
    cadastrar_usuario, atualizar_usuario, alterar_senha, excluir_usuario,
    listar_usuarios, usuario_para_dict,
)
from utils.decorators import login_obrigatorio, perfil_obrigatorio

usuarios_bp = Blueprint("usuarios_api", __name__, url_prefix="/api")


def _buscar(usuario_id):
    u = db.session.get(Usuario, usuario_id)
    return u if u and not u.excluido else None


@usuarios_bp.get("/me")
@login_obrigatorio
def me():
    return jsonify(usuario=usuario_para_dict(g.usuario))


@usuarios_bp.get("/usuarios")
@perfil_obrigatorio("admin")
def listar():
    return jsonify(usuarios=[usuario_para_dict(u) for u in listar_usuarios()])


@usuarios_bp.post("/usuarios")
@perfil_obrigatorio("admin")
def criar():
    d = request.get_json(silent=True) or {}
    try:
        u = cadastrar_usuario(d.get("nome"), d.get("login"), d.get("senha"),
                              d.get("perfil"), d.get("email"))
    except ValueError as e:
        db.session.rollback()
        return jsonify(erro=str(e)), 400
    return jsonify(usuario=usuario_para_dict(u)), 201


@usuarios_bp.get("/usuarios/<int:usuario_id>")
@perfil_obrigatorio("admin")
def obter(usuario_id):
    u = _buscar(usuario_id)
    if not u:
        return jsonify(erro="Usuário não encontrado."), 404
    return jsonify(usuario=usuario_para_dict(u))


@usuarios_bp.put("/usuarios/<int:usuario_id>")
@perfil_obrigatorio("admin")
def atualizar(usuario_id):
    u = _buscar(usuario_id)
    if not u:
        return jsonify(erro="Usuário não encontrado."), 404
    d = request.get_json(silent=True) or {}
    try:
        atualizar_usuario(u, d, eh_o_proprio=(u.id == g.usuario.id))
    except ValueError as e:
        db.session.rollback()
        return jsonify(erro=str(e)), 400
    return jsonify(usuario=usuario_para_dict(u))


@usuarios_bp.put("/usuarios/<int:usuario_id>/senha")
@login_obrigatorio
def trocar_senha(usuario_id):
    alvo = _buscar(usuario_id)
    if not alvo:
        return jsonify(erro="Usuário não encontrado."), 404

    eh_o_proprio = alvo.id == g.usuario.id
    if not eh_o_proprio and g.usuario.perfil != "admin":
        return jsonify(erro="Sem permissão."), 403

    d = request.get_json(silent=True) or {}
    if eh_o_proprio and not check_password_hash(alvo.senha, d.get("senha_atual") or ""):
        return jsonify(erro="Senha atual incorreta."), 400

    try:
        alterar_senha(alvo, d.get("nova_senha"))
    except ValueError as e:
        db.session.rollback()
        return jsonify(erro=str(e)), 400
    return jsonify(mensagem="Senha alterada.")


@usuarios_bp.delete("/usuarios/<int:usuario_id>")
@perfil_obrigatorio("admin")
def excluir(usuario_id):
    u = _buscar(usuario_id)
    if not u:
        return jsonify(erro="Usuário não encontrado."), 404
    if u.id == g.usuario.id:
        return jsonify(erro="Você não pode excluir a si mesmo."), 400
    excluir_usuario(u)
    return jsonify(mensagem="Usuário excluído.")