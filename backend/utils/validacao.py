from decimal import Decimal, InvalidOperation


def para_decimal(valor, campo="Valor", permitir_zero=True):
    try:
        numero = Decimal(str(valor).replace(",", "."))
    except (InvalidOperation, ValueError):
        raise ValueError(f"{campo} inválido.")
    if not numero.is_finite():
        raise ValueError(f"{campo} inválido.")
    if numero < 0 or (numero == 0 and not permitir_zero):
        raise ValueError(f"{campo} deve ser maior que zero." if not permitir_zero
                         else f"{campo} não pode ser negativo.")
    return numero