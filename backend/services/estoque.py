from database import db
from models.produto import Produto
from models.movimentacao import Movimentacao
from utils.validacao import para_decimal

TIPOS = ("entrada", "saida", "ajuste")


def movimentar(produto_id, tipo, quantidade, usuario_id, motivo=None, commit=True):
    if tipo not in TIPOS:
        raise ValueError(f"Tipo inválido. Use: {', '.join(TIPOS)}.")
    try:
        produto_id = int(produto_id)
    except (TypeError, ValueError):
        raise ValueError("Produto inválido.")

    if tipo == "ajuste":
        qtd = para_decimal(quantidade, "Quantidade contada")
        if not motivo:
            raise ValueError("Informe o motivo do ajuste.")
    else:
        qtd = para_decimal(quantidade, "Quantidade", permitir_zero=False)

    # Trava a linha do produto até o fim da transação (evita saldo negativo por concorrência).
    produto = db.session.execute(
        db.select(Produto)
        .where(Produto.id == produto_id, Produto.excluido == 0)
        .with_for_update()
    ).scalar_one_or_none()
    if not produto:
        raise LookupError("Produto não encontrado.")

    anterior = produto.quantidade_atual
    if tipo == "entrada":
        novo = anterior + qtd
    elif tipo == "saida":
        if qtd > anterior:
            raise ValueError(f"Saldo insuficiente. Disponível: {anterior}.")
        novo = anterior - qtd
    else:  # ajuste: a quantidade informada é a contagem real (novo saldo)
        novo = qtd

    produto.quantidade_atual = novo
    mov = Movimentacao(
        produto_id=produto.id,
        usuario_id=usuario_id,
        tipo=tipo,
        quantidade=qtd,
        saldo_anterior=anterior,
        saldo_apos=novo,
        motivo=(motivo or None),
    )
    db.session.add(mov)

    if commit:
        db.session.commit()
    return mov