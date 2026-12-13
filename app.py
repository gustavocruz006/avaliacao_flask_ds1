import os
from flask import Flask
from extensions import db
from models import Categoria, Produto, Movimentacao
app = Flask(__name__)

app.config["SECRET_KEY"] = "chave-secreta"
app.config["SQLALCHEMY_DATABASE_URI"] = "sqlite:///produtos.db"
app.config["SQLALCHEMY_TRACK_MODIFICATIONS"] = False
app.config["UPLOAD_FOLDER"] = os.path.join(app.root_path, "static", "uploads")

os.makedirs(app.config["UPLOAD_FOLDER"], exist_ok=True)

db.init_app(app)

from models import Categoria, Produto
from routes import rotas

app.register_blueprint(rotas)

def criar_banco():
    with app.app_context():
        db.create_all()

        if Categoria.query.count() == 0:
            categorias = [
                Categoria(nome="Eletrônicos"),
                Categoria(nome="Informática"),
                Categoria(nome="Acessórios")
            ]

            db.session.add_all(categorias)
            db.session.commit()


if __name__ == "__main__":
    criar_banco()
    app.run(debug=True)