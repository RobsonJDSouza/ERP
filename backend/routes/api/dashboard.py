from flask import Blueprint, jsonify

from database import db
from models.movimentacao import Movimentacao
from models.produto import Produto
from utils.decorators import login_obrigatorio

dashboard_bp = Blueprint(
    "dashboard_api",
    __name__,
    url_prefix="/api"
)


@dashboard_bp.get("/dashboard")
@login_obrigatorio
def dashboard():
    """
    Consultar indicadores do dashboard
    ---
    tags:
      - Dashboard
    responses:
      200:
        description: Indicadores retornados com sucesso
        schema:
          type: object
          properties:
            total_produtos:
              type: integer
              example: 150
            sem_estoque:
              type: integer
              example: 10
            abaixo_minimo:
              type: integer
              example: 15
            valor_em_estoque:
              type: number
              format: float
              example: 25000.50
            ultimas_movimentacoes:
              type: array
              items:
                type: object
      401:
        description: Usuário não autenticado
    """

    ativos = Produto.query.filter_by(excluido=0)

    valor_estoque = db.session.query(
        db.func.coalesce(
            db.func.sum(
                Produto.quantidade_atual * Produto.preco_custo
            ),
            0
        )
    ).filter(Produto.excluido == 0).scalar()

    abaixo_minimo = ativos.filter(
        Produto.estoque_minimo > 0,
        Produto.quantidade_atual <= Produto.estoque_minimo,
    ).count()

    ultimas = Movimentacao.query.order_by(
        Movimentacao.data.desc(),
        Movimentacao.id.desc()
    ).limit(10).all()

    return jsonify(
        total_produtos=ativos.count(),
        sem_estoque=ativos.filter(
            Produto.quantidade_atual <= 0
        ).count(),
        abaixo_minimo=abaixo_minimo,
        valor_em_estoque=float(valor_estoque),
        ultimas_movimentacoes=[
            m.to_dict() for m in ultimas
        ],
    )