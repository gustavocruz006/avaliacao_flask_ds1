from datetime import datetime
from extensions import db


class Categoria(db.Model):
    __tablename__ = "categorias"

    id = db.Column(db.Integer, primary_key=True)
    nome = db.Column(db.String(80), nullable=False, unique=True)

    produtos = db.relationship(
        "Produto",
        back_populates="categoria",
        cascade="all, delete-orphan"
    )


class Produto(db.Model):
    __tablename__ = "produtos"

    id = db.Column(db.Integer, primary_key=True)
    nome = db.Column(db.String(120), nullable=False)
    preco = db.Column(db.Float, nullable=False)
    estoque = db.Column(db.Integer, nullable=False, default=0)
    imagem = db.Column(db.String(255), nullable=False, default="padrao.png")
    categoria_id = db.Column(
        db.Integer,
        db.ForeignKey("categorias.id"),
        nullable=False
    )

    categoria = db.relationship("Categoria", back_populates="produtos")
    movimentacoes = db.relationship(
        "Movimentacao",
        back_populates="produto",
        cascade="all, delete-orphan"
    )


class Movimentacao(db.Model):
    __tablename__ = "movimentacoes"

    id = db.Column(db.Integer, primary_key=True)
    produto_id = db.Column(
        db.Integer,
        db.ForeignKey("produtos.id"),
        nullable=False
    )
    tipo = db.Column(db.String(20), nullable=False)  # "Entrada" ou "Saída"
    quantidade = db.Column(db.Integer, nullable=False)
    data_hora = db.Column(db.DateTime, nullable=False, default=datetime.now)

    produto = db.relationship("Produto", back_populates="movimentacoes")