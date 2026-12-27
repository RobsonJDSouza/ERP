from flask import Blueprint, request, jsonify, g

from database import db
from models.produto import Produto
from services.produtos import cadastrar_produto, atualizar_produto
from utils.decorators import login_obrigatorio, perfil_obrigatorio

produtos_bp = Blueprint(
    "produtos_api",
    __name__,
    url_prefix="/api/produtos"
)


def _buscar(produto_id):
    p = db.session.get(Produto, produto_id)
    return p if p and not p.excluido else None


# ==========================================
# LISTAR PRODUTOS
# ==========================================

@produtos_bp.get("")
@login_obrigatorio
def listar():
    """
    Listar produtos com filtros e paginação
    ---
    tags:
      - Produtos
    parameters:
      - name: busca
        in: query
        type: string
        description: Pesquisa por nome ou código.
      - name: categoria_id
        in: query
        type: integer
        description: Filtrar por categoria.
      - name: abaixo_minimo
        in: query
        type: integer
        enum: [0, 1]
        description: Use 1 para filtrar estoque mínimo.
      - name: pagina
        in: query
        type: integer
        default: 1
      - name: por_pagina
        in: query
        type: integer
        default: 20
        maximum: 100
    responses:
      200:
        description: Lista paginada de produtos.
      401:
        description: Usuário não autenticado.
    """
    q = Produto.query.filter_by(excluido=0)

    busca = request.args.get("busca", "").strip()

    if busca:
        q = q.filter(
            db.or_(
                Produto.nome.ilike(f"%{busca}%"),
                Produto.codigo.ilike(f"%{busca}%")
            )
        )

    categoria_id = request.args.get("categoria_id", type=int)

    if categoria_id:
        q = q.filter(Produto.categoria_id == categoria_id)

    if request.args.get("abaixo_minimo") == "1":
        q = q.filter(
            Produto.estoque_minimo > 0,
            Produto.quantidade_atual <= Produto.estoque_minimo
        )

    pagina = request.args.get("pagina", 1, type=int)
    por_pagina = min(
        request.args.get("por_pagina", 20, type=int),
        100
    )

    pag = q.order_by(Produto.nome).paginate(
        page=pagina,
        per_page=por_pagina,
        error_out=False
    )

    return jsonify(
        produtos=[p.to_dict() for p in pag.items],
        pagina=pag.page,
        paginas=pag.pages,
        total=pag.total,
    )


# ==========================================
# CONSULTAR PRODUTO POR ID
# ==========================================

@produtos_bp.get("/<int:produto_id>")
@login_obrigatorio
def obter(produto_id):
    """
    Consultar produto por ID
    ---
    tags:
      - Produtos
    parameters:
      - name: produto_id
        in: path
        type: integer
        required: true
        description: ID do produto.
    responses:
      200:
        description: Produto encontrado.
      401:
        description: Usuário não autenticado.
      404:
        description: Produto não encontrado.
    """
    p = _buscar(produto_id)

    if not p:
        return jsonify(
            erro="Produto não encontrado."
        ), 404

    return jsonify(produto=p.to_dict())


# ==========================================
# CADASTRAR PRODUTO
# ==========================================

@produtos_bp.post("")
@perfil_obrigatorio("admin", "estoquista")
def criar():
    """
    Cadastrar produto
    ---
    tags:
      - Produtos
    consumes:
      - application/json
    parameters:
      - name: dados
        in: body
        required: true
        schema:
          type: object
          additionalProperties: true
    responses:
      201:
        description: Produto cadastrado.
      400:
        description: Dados inválidos.
      401:
        description: Usuário não autenticado.
      403:
        description: Sem permissão.
    """
    d = request.get_json(silent=True) or {}

    try:
        p = cadastrar_produto(d, g.usuario.id)
    except ValueError as e:
        db.session.rollback()
        return jsonify(erro=str(e)), 400

    return jsonify(produto=p.to_dict()), 201


# ==========================================
# ATUALIZAR PRODUTO
# ==========================================

@produtos_bp.put("/<int:produto_id>")
@perfil_obrigatorio("admin", "estoquista")
def atualizar(produto_id):
    """
    Atualizar produto
    ---
    tags:
      - Produtos
    consumes:
      - application/json
    parameters:
      - name: produto_id
        in: path
        type: integer
        required: true
        description: ID do produto.
      - name: dados
        in: body
        required: true
        schema:
          type: object
          additionalProperties: true
    responses:
      200:
        description: Produto atualizado.
      400:
        description: Dados inválidos.
      401:
        description: Usuário não autenticado.
      403:
        description: Sem permissão.
      404:
        description: Produto não encontrado.
    """
    p = _buscar(produto_id)

    if not p:
        return jsonify(
            erro="Produto não encontrado."
        ), 404

    d = request.get_json(silent=True) or {}

    try:
        atualizar_produto(p, d)
    except ValueError as e:
        db.session.rollback()
        return jsonify(erro=str(e)), 400

    return jsonify(produto=p.to_dict())


# ==========================================
# EXCLUIR PRODUTO
# ==========================================

@produtos_bp.delete("/<int:produto_id>")
@perfil_obrigatorio("admin")
def excluir(produto_id):
    """
    Excluir produto
    ---
    tags:
      - Produtos
    parameters:
      - name: produto_id
        in: path
        type: integer
        required: true
        description: ID do produto.
    responses:
      200:
        description: Produto excluído.
      401:
        description: Usuário não autenticado.
      403:
        description: Sem permissão.
      404:
        description: Produto não encontrado.
    """
    p = _buscar(produto_id)

    if not p:
        return jsonify(
            erro="Produto não encontrado."
        ), 404

    p.excluido = 1
    db.session.commit()

    return jsonify(mensagem="Produto excluído.")