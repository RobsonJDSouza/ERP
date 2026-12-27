from pathlib import Path
from flask import Flask, render_template, redirect
from sqlalchemy import text
from config import Config
from database import db
import models  # noqa: F401  (registra todas as tabelas)
from routes.auth import auth_bp
from routes.api.usuarios import usuarios_bp
from routes.api.categorias import categorias_bp
from routes.api.produtos import produtos_bp
from routes.api.estoque import estoque_bp
from routes.api.dashboard import dashboard_bp
from utils.decorators import login_obrigatorio
from flasgger import Swagger


def criar_app():
    frontend = Path(__file__).resolve().parent.parent / "frontend"

    app = Flask(
        __name__,
        template_folder=str(frontend / "pages"),
        static_folder=str(frontend),
    )
    app.config.from_object(Config)
    db.init_app(app)
    Swagger(app)

    for bp in (auth_bp, usuarios_bp, categorias_bp,
               produtos_bp, estoque_bp, dashboard_bp):
        app.register_blueprint(bp)

    with app.app_context():
        db.create_all()

    @app.route("/")
    def inicio():
         return redirect("/login")

    @app.route("/painel")
    @login_obrigatorio
    def painel():
        return "Login realizado! (painel em construção)"

    @app.route("/teste-banco")
    def teste_banco():
        try:
            db.session.execute(text("SELECT 1"))
            return "Conexão com PostgreSQL realizada com sucesso!"
        except Exception:
            return "Erro na conexão com o banco.", 500

    return app


if __name__ == "__main__":
    app = criar_app()
    app.run(debug=True)