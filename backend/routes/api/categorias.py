from flask import Blueprint, request, jsonify

from database import db
from models.categoria import Categoria
from models.produto import Produto
from utils.decorators import login_obrigatorio, perfil_obrigatorio

categorias_bp = Blueprint("categorias_api", __name__, url_prefix="/api/categorias")


def _buscar(categoria_id):
    c = db.session.get(Categoria, categoria_id)
    return c if c and not c.excluido else None


@categorias_bp.get("")
@login_obrigatorio
def listar():
    itens = Categoria.query.filter_by(excluido=0).order_by(Categoria.nome).all()
    return jsonify(categorias=[c.to_dict() for c in itens])


@categorias_bp.post("")
@perfil_obrigatorio("admin", "estoquista")
def criar():
    nome = ((request.get_json(silent=True) or {}).get("nome") or "").strip()
    if not nome:
        return jsonify(erro="Informe o nome."), 400

    existente = Categoria.query.filter(db.func.lower(Categoria.nome) == nome.lower()).first()
    if existente and not existente.excluido:
        return jsonify(erro="Categoria já existe."), 409
    if existente:  # reativa uma categoria excluída com o mesmo nome
        existente.excluido = 0
        existente.nome = nome
        db.session.commit()
        return jsonify(categoria=existente.to_dict()), 201

    c = Categoria(nome=nome)
    db.session.add(c)
    db.session.commit()
    return jsonify(categoria=c.to_dict()), 201


@categorias_bp.put("/<int:categoria_id>")
@perfil_obrigatorio("admin", "estoquista")
def atualizar(categoria_id):
    c = _buscar(categoria_id)
    if not c:
        return jsonify(erro="Categoria não encontrada."), 404
    nome = ((request.get_json(silent=True) or {}).get("nome") or "").strip()
    if not nome:
        return jsonify(erro="Informe o nome."), 400
    outra = Categoria.query.filter(
        db.func.lower(Categoria.nome) == nome.lower(), Categoria.id != c.id
    ).first()
    if outra:
        return jsonify(erro="Categoria já existe."), 409
    c.nome = nome
    db.session.commit()
    return jsonify(categoria=c.to_dict())


@categorias_bp.delete("/<int:categoria_id>")
@perfil_obrigatorio("admin")
def excluir(categoria_id):
    c = _buscar(categoria_id)
    if not c:
        return jsonify(erro="Categoria não encontrada."), 404
    em_uso = Produto.query.filter_by(categoria_id=c.id, excluido=0).count()
    if em_uso:
        return jsonify(erro=f"Há {em_uso} produto(s) nesta categoria."), 409
    c.excluido = 1
    db.session.commit()
    return jsonify(mensagem="Categoria excluída.")