from flask import Blueprint, request, redirect, url_for, render_template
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

@auth_bp.route("/esqueci-senha", methods=["GET", "POST"])
def esqueci_senha():

    if request.method == "POST":

        email = request.form.get("email", "").strip()

        if email:
            return render_template("confirmacao_email.html")

    return render_template("esqueci_senha.html")

@auth_bp.route("/nova-senha", methods=["GET"])
def nova_senha():

    return render_template("nova_senha.html")