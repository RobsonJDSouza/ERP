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


# =====================================================
# CONSULTAR USUÁRIO LOGADO
# =====================================================

@usuarios_bp.get("/me")
@login_obrigatorio
def me():
    """
    Consultar usuário logado
    ---
    tags:
      - Usuários
    responses:
      200:
        description: Dados do usuário autenticado.
      401:
        description: Usuário não autenticado.
    """
    return jsonify(usuario=usuario_para_dict(g.usuario))


# =====================================================
# LISTAR USUÁRIOS
# =====================================================

@usuarios_bp.get("/usuarios")
@perfil_obrigatorio("admin")
def listar():
    """
    Listar todos os usuários
    ---
    tags:
      - Usuários
    responses:
      200:
        description: Lista de usuários cadastrados.
      401:
        description: Usuário não autenticado.
      403:
        description: Sem permissão.
    """
    return jsonify(
        usuarios=[usuario_para_dict(u) for u in listar_usuarios()]
    )


# =====================================================
# CADASTRAR USUÁRIO
# =====================================================

@usuarios_bp.post("/usuarios")
@perfil_obrigatorio("admin")
def criar():
    """
    Cadastrar novo usuário
    ---
    tags:
      - Usuários
    consumes:
      - application/json
    parameters:
      - name: dados
        in: body
        required: true
        schema:
          type: object
          required:
            - nome
            - login
            - senha
            - perfil
          properties:
            nome:
              type: string
              example: João Silva
            login:
              type: string
              example: joao
            senha:
              type: string
              format: password
              example: Senha123!
            email:
              type: string
              example: joao@example.com
            perfil:
              type: string
              enum:
                - admin
                - estoquista
                - consulta
              example: estoquista
    responses:
      201:
        description: Usuário cadastrado com sucesso.
      400:
        description: Dados inválidos ou login já cadastrado.
      401:
        description: Usuário não autenticado.
      403:
        description: Sem permissão.
    """
    d = request.get_json(silent=True) or {}

    try:
        u = cadastrar_usuario(
            d.get("nome"),
            d.get("login"),
            d.get("senha"),
            d.get("perfil"),
            d.get("email")
        )
    except ValueError as e:
        db.session.rollback()
        return jsonify(erro=str(e)), 400

    return jsonify(usuario=usuario_para_dict(u)), 201


# =====================================================
# CONSULTAR USUÁRIO POR ID
# =====================================================

@usuarios_bp.get("/usuarios/<int:usuario_id>")
@perfil_obrigatorio("admin")
def obter(usuario_id):
    """
    Consultar usuário por ID
    ---
    tags:
      - Usuários
    parameters:
      - name: usuario_id
        in: path
        type: integer
        required: true
        description: ID do usuário.
    responses:
      200:
        description: Usuário encontrado.
      404:
        description: Usuário não encontrado.
      401:
        description: Usuário não autenticado.
      403:
        description: Sem permissão.
    """
    u = _buscar(usuario_id)

    if not u:
        return jsonify(erro="Usuário não encontrado."), 404

    return jsonify(usuario=usuario_para_dict(u))


# =====================================================
# ATUALIZAR USUÁRIO
# =====================================================

@usuarios_bp.put("/usuarios/<int:usuario_id>")
@perfil_obrigatorio("admin")
def atualizar(usuario_id):
    """
    Atualizar dados do usuário
    ---
    tags:
      - Usuários
    consumes:
      - application/json
    parameters:
      - name: usuario_id
        in: path
        type: integer
        required: true
        description: ID do usuário.
      - name: dados
        in: body
        required: true
        schema:
          type: object
          properties:
            nome:
              type: string
              example: João Silva
            email:
              type: string
              example: joao@example.com
            perfil:
              type: string
              enum:
                - admin
                - estoquista
                - consulta
              example: consulta
    responses:
      200:
        description: Usuário atualizado com sucesso.
      400:
        description: Dados inválidos.
      404:
        description: Usuário não encontrado.
      401:
        description: Usuário não autenticado.
      403:
        description: Sem permissão.
    """
    u = _buscar(usuario_id)

    if not u:
        return jsonify(erro="Usuário não encontrado."), 404

    d = request.get_json(silent=True) or {}

    try:
        atualizar_usuario(
            u,
            d,
            eh_o_proprio=(u.id == g.usuario.id)
        )
    except ValueError as e:
        db.session.rollback()
        return jsonify(erro=str(e)), 400

    return jsonify(usuario=usuario_para_dict(u))


# =====================================================
# ALTERAR SENHA
# =====================================================

@usuarios_bp.put("/usuarios/<int:usuario_id>/senha")
@login_obrigatorio
def trocar_senha(usuario_id):
    """
    Alterar senha do usuário
    ---
    tags:
      - Usuários
    consumes:
      - application/json
    parameters:
      - name: usuario_id
        in: path
        type: integer
        required: true
        description: ID do usuário.
      - name: dados
        in: body
        required: true
        schema:
          type: object
          required:
            - nova_senha
          properties:
            senha_atual:
              type: string
              format: password
              description: Obrigatória ao alterar a própria senha.
            nova_senha:
              type: string
              format: password
              description: Mínimo de 8 caracteres.
    responses:
      200:
        description: Senha alterada com sucesso.
      400:
        description: Senha atual incorreta ou nova senha inválida.
      404:
        description: Usuário não encontrado.
      401:
        description: Usuário não autenticado.
      403:
        description: Sem permissão.
    """
    alvo = _buscar(usuario_id)

    if not alvo:
        return jsonify(erro="Usuário não encontrado."), 404

    eh_o_proprio = alvo.id == g.usuario.id

    if not eh_o_proprio and g.usuario.perfil != "admin":
        return jsonify(erro="Sem permissão."), 403

    d = request.get_json(silent=True) or {}

    if eh_o_proprio and not check_password_hash(
        alvo.senha, d.get("senha_atual") or ""
    ):
        return jsonify(erro="Senha atual incorreta."), 400

    try:
        alterar_senha(alvo, d.get("nova_senha"))
    except ValueError as e:
        db.session.rollback()
        return jsonify(erro=str(e)), 400

    return jsonify(mensagem="Senha alterada.")


# =====================================================
# EXCLUIR USUÁRIO
# =====================================================

@usuarios_bp.delete("/usuarios/<int:usuario_id>")
@perfil_obrigatorio("admin")
def excluir(usuario_id):
    """
    Excluir usuário
    ---
    tags:
      - Usuários
    parameters:
      - name: usuario_id
        in: path
        type: integer
        required: true
        description: ID do usuário.
    responses:
      200:
        description: Usuário excluído com sucesso.
      400:
        description: Não é permitido excluir a si mesmo.
      404:
        description: Usuário não encontrado.
      401:
        description: Usuário não autenticado.
      403:
        description: Sem permissão.
    """
    u = _buscar(usuario_id)

    if not u:
        return jsonify(erro="Usuário não encontrado."), 404

    if u.id == g.usuario.id:
        return jsonify(
            erro="Você não pode excluir a si mesmo."
        ), 400

    excluir_usuario(u)

    return jsonify(mensagem="Usuário excluído.")