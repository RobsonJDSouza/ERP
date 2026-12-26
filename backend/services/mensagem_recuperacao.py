def montar_mensagem(link_recuperacao):

    return f"""Olá!

Recebemos uma solicitação de recuperação de senha
para o Sistema de Gestão.

Para cadastrar uma nova senha, acesse o link abaixo:

{link_recuperacao}

O link terá validade de 15 minutos.

Se você não solicitou a alteração de senha,
ignore este e-mail.

Equipe do Sistema de Gestão
"""