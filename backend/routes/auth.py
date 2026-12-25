from flask import Blueprint, request, redirect, url_for
from services.usuarios import autenticar_usuario

auth_bp = Blueprint("auth", __name__)


@auth_bp.route("/login", methods=["POST"])
def login():

    login = request.form.get("login")
    senha = request.form.get("senha")

    usuario = autenticar_usuario(login, senha)

    if usuario:
        return "Login realizado com sucesso!"

    return "Login ou senha inválidos!", 401