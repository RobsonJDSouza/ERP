from flask import Flask, render_template
from pathlib import Path
from config import Config
from database import db
from models import Usuario
from sqlalchemy import text
from routes.auth import auth_bp


def criar_app():

    # Localização da pasta frontend
    frontend = Path(__file__).resolve().parent.parent / "frontend"

    app = Flask(
        __name__,
        template_folder=str(frontend / "pages"),
        static_folder=str(frontend)
    )

    app.config.from_object(Config)
    db.init_app(app)
    app.register_blueprint(auth_bp)

    with app.app_context():
        db.create_all()

    # Tela inicial
    @app.route("/")
    def inicio():
        return render_template("login.html")

    # Teste do banco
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