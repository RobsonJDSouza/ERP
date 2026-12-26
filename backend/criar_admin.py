from getpass import getpass
from werkzeug.security import generate_password_hash

from app import criar_app
from database import db
from models.usuarios import Usuario
from services.usuarios import cadastrar_usuario, validar_senha

app = criar_app()

with app.app_context():
    senha = getpass("Senha do admin (mín. 8 caracteres): ")
    validar_senha(senha)

    usuario = Usuario.query.filter_by(login="admin").first()

    if usuario:
        usuario.senha = generate_password_hash(senha)
        usuario.perfil = "admin"
        usuario.excluido = 0
        db.session.commit()
        print("Admin já existia: senha redefinida e perfil ajustado.")
    else:
        usuario = cadastrar_usuario("Administrador", "admin", senha, "admin",
                                    "seuemail@gmail.com")
        print("Admin criado:", usuario.id)