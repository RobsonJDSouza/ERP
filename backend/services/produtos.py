from database import db
from models.categoria import Categoria
from models.produto import Produto
from services.estoque import movimentar
from utils.validacao import para_decimal


def _categoria_valida(categoria_id):
    if categoria_id in (None, ""):
        return None
    categoria = db.session.get(Categoria, categoria_id)
    if not categoria or categoria.excluido:
        raise ValueError("Categoria não encontrada.")
    return categoria.id


def cadastrar_produto(dados, usuario_id):
    codigo = (dados.get("codigo") or "").strip().upper()
    nome = (dados.get("nome") or "").strip()
    if not codigo or not nome:
        raise ValueError("Informe código e nome.")
    if Produto.query.filter_by(codigo=codigo).first():
        raise ValueError("Código já cadastrado.")

    produto = Produto(
        codigo=codigo,
        nome=nome,
        descricao=(dados.get("descricao") or "").strip() or None,
        categoria_id=_categoria_valida(dados.get("categoria_id")),
        unidade=(dados.get("unidade") or "un").strip()[:10],
        preco_custo=para_decimal(dados.get("preco_custo", 0), "Preço de custo"),
        preco_venda=para_decimal(dados.get("preco_venda", 0), "Preço de venda"),
        estoque_minimo=para_decimal(dados.get("estoque_minimo", 0), "Estoque mínimo"),
    )
    db.session.add(produto)
    db.session.flush()

    inicial = para_decimal(dados.get("estoque_inicial", 0), "Estoque inicial")
    if inicial > 0:
        movimentar(produto.id, "entrada", inicial, usuario_id,
                   "Estoque inicial", commit=False)

    db.session.commit()
    return produto


def atualizar_produto(produto, dados):
    if "codigo" in dados:
        codigo = (dados["codigo"] or "").strip().upper()
        if not codigo:
            raise ValueError("Código não pode ficar vazio.")
        outro = Produto.query.filter(Produto.codigo == codigo, Produto.id != produto.id).first()
        if outro:
            raise ValueError("Código já cadastrado.")
        produto.codigo = codigo
    if "nome" in dados:
        nome = (dados["nome"] or "").strip()
        if not nome:
            raise ValueError("Nome não pode ficar vazio.")
        produto.nome = nome
    if "descricao" in dados:
        produto.descricao = (dados["descricao"] or "").strip() or None
    if "categoria_id" in dados:
        produto.categoria_id = _categoria_valida(dados["categoria_id"])
    if "unidade" in dados:
        produto.unidade = (dados["unidade"] or "un").strip()[:10]
    if "preco_custo" in dados:
        produto.preco_custo = para_decimal(dados["preco_custo"], "Preço de custo")
    if "preco_venda" in dados:
        produto.preco_venda = para_decimal(dados["preco_venda"], "Preço de venda")
    if "estoque_minimo" in dados:
        produto.estoque_minimo = para_decimal(dados["estoque_minimo"], "Estoque mínimo")
    # quantidade_atual NÃO é editável aqui: só por movimentação.
    db.session.commit()
    return produto