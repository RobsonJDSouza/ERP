from flask import Blueprint, request, jsonify, g

from database import db
from models.produto import Produto
from services.produtos import cadastrar_produto, atualizar_produto
from utils.decorators import login_obrigatorio, perfil_obrigatorio

produtos_bp = Blueprint("produtos_api", __name__, url_prefix="/api/produtos")


def _buscar(produto_id):
    p = db.session.get(Produto, produto_id)
    return p if p and not p.excluido else None


@produtos_bp.get("")
@login_obrigatorio
def listar():
    q = Produto.query.filter_by(excluido=0)

    busca = request.args.get("busca", "").strip()
    if busca:
        q = q.filter(db.or_(Produto.nome.ilike(f"%{busca}%"),
                            Produto.codigo.ilike(f"%{busca}%")))

    categoria_id = request.args.get("categoria_id", type=int)
    if categoria_id:
        q = q.filter(Produto.categoria_id == categoria_id)

    if request.args.get("abaixo_minimo") == "1":
        q = q.filter(Produto.estoque_minimo > 0,
                     Produto.quantidade_atual <= Produto.estoque_minimo)

    pagina = request.args.get("pagina", 1, type=int)
    por_pagina = min(request.args.get("por_pagina", 20, type=int), 100)
    pag = q.order_by(Produto.nome).paginate(page=pagina, per_page=por_pagina, error_out=False)

    return jsonify(
        produtos=[p.to_dict() for p in pag.items],
        pagina=pag.page, paginas=pag.pages, total=pag.total,
    )


@produtos_bp.get("/<int:produto_id>")
@login_obrigatorio
def obter(produto_id):
    p = _buscar(produto_id)
    if not p:
        return jsonify(erro="Produto não encontrado."), 404
    return jsonify(produto=p.to_dict())


@produtos_bp.post("")
@perfil_obrigatorio("admin", "estoquista")
def criar():
    d = request.get_json(silent=True) or {}
    try:
        p = cadastrar_produto(d, g.usuario.id)
    except ValueError as e:
        db.session.rollback()
        return jsonify(erro=str(e)), 400
    return jsonify(produto=p.to_dict()), 201


@produtos_bp.put("/<int:produto_id>")
@perfil_obrigatorio("admin", "estoquista")
def atualizar(produto_id):
    p = _buscar(produto_id)
    if not p:
        return jsonify(erro="Produto não encontrado."), 404
    d = request.get_json(silent=True) or {}
    try:
        atualizar_produto(p, d)
    except ValueError as e:
        db.session.rollback()
        return jsonify(erro=str(e)), 400
    return jsonify(produto=p.to_dict())


@produtos_bp.delete("/<int:produto_id>")
@perfil_obrigatorio("admin")
def excluir(produto_id):
    p = _buscar(produto_id)
    if not p:
        return jsonify(erro="Produto não encontrado."), 404
    p.excluido = 1
    db.session.commit()
    return jsonify(mensagem="Produto excluído.")