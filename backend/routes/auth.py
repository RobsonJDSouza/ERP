from flask import (
    Blueprint, request, redirect,
    render_template, session, current_app
)

from services.usuarios import autenticar_usuario
from services.recuperacao import (
    solicitar_recuperacao,
    usuario_do_token,
    redefinir_senha
)

auth_bp = Blueprint("auth", __name__)


@auth_bp.route("/login", methods=["GET", "POST"])
def login():
    if request.method == "GET":
        if session.get("usuario_id"):
            return redirect("/painel")

        return render_template("login.html")

    login_ = request.form.get("login", "").strip()
    senha = request.form.get("senha", "")

    usuario = autenticar_usuario(login_, senha)

    if not usuario:
        return render_template(
            "login.html",
            erro="Login ou senha inválidos."
        ), 401

    session.clear()
    session["usuario_id"] = usuario.id

    return redirect("/painel")


@auth_bp.route("/logout")
def logout():
    session.clear()
    return redirect("/")


@auth_bp.route("/esqueci-senha", methods=["GET", "POST"])
def esqueci_senha():
    if request.method == "POST":
        email = request.form.get("email", "").strip()

        if email:
            try:
                solicitar_recuperacao(email)
            except Exception as e:
                current_app.logger.error(
                    f"Falha na recuperação de senha: {e}"
                )

            return render_template("confirmacao_email.html")

    return render_template("esqueci_senha.html")


@auth_bp.route("/nova-senha/<token>", methods=["GET", "POST"])
def nova_senha(token):
    usuario = usuario_do_token(token)

    if not usuario:
        return render_template(
            "esqueci_senha.html",
            erro="Link inválido ou expirado. Solicite um novo."
        ), 400

    if request.method == "POST":
        senha = request.form.get("senha", "")
        confirmar = request.form.get("confirmar_senha", "")

        if senha != confirmar:
            return render_template(
                "nova_senha.html",
                erro="As senhas não coincidem."
            ), 400

        try:
            redefinir_senha(usuario, senha)
        except ValueError as e:
            return render_template(
                "nova_senha.html",
                erro=str(e)
            ), 400

        return render_template(
            "login.html",
            sucesso="Senha alterada. Faça login."
        )

    return render_template("nova_senha.html")