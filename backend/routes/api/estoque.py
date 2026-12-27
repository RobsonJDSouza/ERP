from datetime import datetime, timedelta
from io import BytesIO

from flask import Blueprint, request, jsonify, g, send_file
from openpyxl import Workbook

from database import db
from models.movimentacao import Movimentacao
from models.produto import Produto
from services.estoque import movimentar
from utils.decorators import login_obrigatorio, perfil_obrigatorio

estoque_bp = Blueprint(
    "estoque_api",
    __name__,
    url_prefix="/api/estoque"
)


def _data(texto):
    try:
        return datetime.strptime(texto, "%Y-%m-%d")
    except (TypeError, ValueError):
        return None


# ==========================================
# MOVIMENTAR ESTOQUE
# ==========================================

@estoque_bp.post("/movimentar")
@perfil_obrigatorio("admin", "estoquista")
def movimentar_estoque():
    """
    Registrar movimentação de estoque
    ---
    tags:
      - Estoque
    consumes:
      - application/json
    parameters:
      - name: dados
        in: body
        required: true
        schema:
          type: object
          required:
            - produto_id
            - tipo
            - quantidade
          properties:
            produto_id:
              type: integer
              example: 1
            tipo:
              type: string
              description: Tipo de movimentação.
            quantidade:
              type: number
              example: 10
            motivo:
              type: string
              example: Entrada de mercadoria
    responses:
      201:
        description: Movimentação registrada.
      400:
        description: Dados inválidos.
      401:
        description: Usuário não autenticado.
      403:
        description: Sem permissão.
      404:
        description: Produto não encontrado.
    """
    d = request.get_json(silent=True) or {}

    try:
        mov = movimentar(
            d.get("produto_id"),
            d.get("tipo"),
            d.get("quantidade"),
            g.usuario.id,
            (d.get("motivo") or "").strip() or None,
        )
    except LookupError as e:
        db.session.rollback()
        return jsonify(erro=str(e)), 404
    except ValueError as e:
        db.session.rollback()
        return jsonify(erro=str(e)), 400

    return jsonify(movimentacao=mov.to_dict()), 201


# ==========================================
# LISTAR MOVIMENTAÇÕES
# ==========================================

@estoque_bp.get("/movimentacoes")
@login_obrigatorio
def listar_movimentacoes():
    """
    Listar movimentações de estoque
    ---
    tags:
      - Estoque
    parameters:
      - name: produto_id
        in: query
        type: integer
        description: Filtrar pelo ID do produto.
      - name: tipo
        in: query
        type: string
        description: Filtrar pelo tipo de movimentação.
      - name: data_inicio
        in: query
        type: string
        format: date
        description: Data inicial no formato AAAA-MM-DD.
      - name: data_fim
        in: query
        type: string
        format: date
        description: Data final no formato AAAA-MM-DD.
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
        description: Lista paginada de movimentações.
      401:
        description: Usuário não autenticado.
    """
    q = Movimentacao.query

    produto_id = request.args.get("produto_id", type=int)
    if produto_id:
        q = q.filter(Movimentacao.produto_id == produto_id)

    tipo = request.args.get("tipo")
    if tipo:
        q = q.filter(Movimentacao.tipo == tipo)

    inicio = _data(request.args.get("data_inicio"))
    if inicio:
        q = q.filter(Movimentacao.data >= inicio)

    fim = _data(request.args.get("data_fim"))
    if fim:
        q = q.filter(Movimentacao.data < fim + timedelta(days=1))

    pagina = request.args.get("pagina", 1, type=int)
    por_pagina = min(
        request.args.get("por_pagina", 20, type=int), 100
    )

    pag = q.order_by(
        Movimentacao.data.desc(),
        Movimentacao.id.desc()
    ).paginate(
        page=pagina,
        per_page=por_pagina,
        error_out=False
    )

    return jsonify(
        movimentacoes=[m.to_dict() for m in pag.items],
        pagina=pag.page,
        paginas=pag.pages,
        total=pag.total,
    )


# ==========================================
# EXPORTAR ESTOQUE PARA EXCEL
# ==========================================

@estoque_bp.get("/exportar")
@login_obrigatorio
def exportar():
    """
    Exportar estoque para Excel
    ---
    tags:
      - Estoque
    produces:
      - application/vnd.openxmlformats-officedocument.spreadsheetml.sheet
    responses:
      200:
        description: Planilha estoque.xlsx.
        schema:
          type: file
      401:
        description: Usuário não autenticado.
    """
    wb = Workbook()
    ws = wb.active
    ws.title = "Estoque"

    ws.append([
        "Código", "Nome", "Categoria", "Unidade",
        "Qtd atual", "Estoque mínimo", "Custo",
        "Venda", "Valor em estoque (custo)"
    ])

    for p in Produto.query.filter_by(
        excluido=0
    ).order_by(Produto.nome):
        ws.append([
            p.codigo,
            p.nome,
            p.categoria.nome if p.categoria else "",
            p.unidade,
            float(p.quantidade_atual),
            float(p.estoque_minimo),
            float(p.preco_custo),
            float(p.preco_venda),
            float(p.quantidade_atual * p.preco_custo),
        ])

    buffer = BytesIO()
    wb.save(buffer)
    buffer.seek(0)

    return send_file(
        buffer,
        as_attachment=True,
        download_name="estoque.xlsx",
        mimetype=(
            "application/vnd.openxmlformats-officedocument."
            "spreadsheetml.sheet"
        ),
    )