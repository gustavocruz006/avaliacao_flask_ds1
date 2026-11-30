import os
import uuid

from flask import render_template, request, redirect, flash, url_for, Blueprint, current_app
from werkzeug.utils import secure_filename
from extensions import db
from models import Produto, Categoria

rotas = Blueprint("rotas", __name__)


# Extensões aceitas para imagens.
EXTENSOES_PERMITIDAS = {"png", "jpg", "jpeg", "gif"}

def extensao_permitida(nome_arquivo):
    return (
        "." in nome_arquivo
        and nome_arquivo.rsplit(".", 1)[1].lower() in EXTENSOES_PERMITIDAS
    )

def salvar_imagem(arquivo):
    nome_seguro = secure_filename(arquivo.filename)
    extensao = nome_seguro.rsplit(".", 1)[1].lower()

    novo_nome = f"{uuid.uuid4().hex}.{extensao}"

    caminho = os.path.join(
        current_app.config["UPLOAD_FOLDER"],
        novo_nome
    )

    arquivo.save(caminho)

    return novo_nome

def remover_imagem(nome):
    """Remove a imagem do produto, mas nunca apaga a imagem padrão."""
    if nome and nome != "padrao.png":
        caminho = os.path.join(current_app.config["UPLOAD_FOLDER"], nome)
        if os.path.isfile(caminho):
            os.remove(caminho)

@rotas.route("/")
def index():
    busca = request.args.get("busca", "").strip()
    consulta = Produto.query

    if busca:
        consulta = consulta.filter(Produto.nome.ilike(f"%{busca}%"))

    produtos = consulta.join(Categoria).order_by(Produto.nome.asc()).all()
    categorias = Categoria.query.order_by(Categoria.nome.asc()).all()

    return render_template(
        "index.html",
        produtos=produtos,
        categorias=categorias,
        busca=busca
    )

@rotas.route("/salvar", methods=["POST"])
def salvar():
    nome = request.form.get("nome", "").strip()
    preco_texto = request.form.get("preco", "").strip()
    categoria_id = request.form.get("categoria_id", "").strip()
    arquivo = request.files.get("foto")

    if len(nome) < 3:
        flash("O nome do produto deve ter pelo menos 3 caracteres.", "danger")
        return redirect(url_for("rotas.index"))

    try:
        preco = float(preco_texto)
    except (TypeError, ValueError):
        flash("Informe um preço válido.", "danger")
        return redirect(url_for("rotas.index"))

    if preco <= 0:
        flash("O preço deve ser maior que zero.", "danger")
        return redirect(url_for("rotas.index"))

    categoria = db.session.get(Categoria, categoria_id) if categoria_id.isdigit() else None
    if categoria is None:
        flash("Selecione uma categoria válida.", "danger")
        return redirect(url_for("rotas.index"))

    nome_imagem = "padrao.png"
    if arquivo and arquivo.filename:
        if not extensao_permitida(arquivo.filename):
            flash("Formato de imagem inválido. Use PNG, JPG, JPEG ou GIF.", "danger")
            return redirect(url_for("rotas.index"))
        nome_imagem = salvar_imagem(arquivo)

    produto = Produto(
        nome=nome,
        preco=preco,
        imagem=nome_imagem,
        categoria_id=categoria.id
    )
    db.session.add(produto)
    db.session.commit()

    flash("Produto cadastrado com sucesso!", "success")
    return redirect(url_for("rotas.index"))

@rotas.route("/editar/<int:id>", methods=["GET", "POST"])
def editar(id):
    produto = db.get_or_404(Produto, id)
    categorias = Categoria.query.order_by(Categoria.nome.asc()).all()

    if request.method == "POST":
        nome = request.form.get("nome", "").strip()
        preco_texto = request.form.get("preco", "").strip()
        categoria_id = request.form.get("categoria_id", "").strip()
        arquivo = request.files.get("foto")

        if len(nome) < 3:
            flash("O nome do produto deve ter pelo menos 3 caracteres.", "danger")
            return redirect(url_for("editar", id=id))

        try:
            preco = float(preco_texto)
        except (TypeError, ValueError):
            flash("Informe um preço válido.", "danger")
            return redirect(url_for("editar", id=id))

        if preco <= 0:
            flash("O preço deve ser maior que zero.", "danger")
            return redirect(url_for("editar", id=id))

        categoria = db.session.get(Categoria, categoria_id) if categoria_id.isdigit() else None
        if categoria is None:
            flash("Selecione uma categoria válida.", "danger")
            return redirect(url_for("editar", id=id))

        imagem_antiga = produto.imagem
        nova_imagem = None
        if arquivo and arquivo.filename:
            if not extensao_permitida(arquivo.filename):
                flash("Formato de imagem inválido. Use PNG, JPG, JPEG ou GIF.", "danger")
                return redirect(url_for("editar", id=id))
            nova_imagem = salvar_imagem(arquivo)

        produto.nome = nome
        produto.preco = preco
        produto.categoria_id = categoria.id
        if nova_imagem:
            produto.imagem = nova_imagem

        db.session.commit()

        if nova_imagem:
            remover_imagem(imagem_antiga)

        flash("Produto atualizado com sucesso!", "success")
        return redirect(url_for("rotas.index"))

    return render_template("editar.html", produto=produto, categorias=categorias)

@rotas.route("/excluir/<int:id>", methods=["POST"])
def excluir(id):
    produto = db.get_or_404(Produto, id)
    imagem = produto.imagem

    db.session.delete(produto)
    db.session.commit()
    remover_imagem(imagem)

    flash("Produto excluído com sucesso!", "success")
    return redirect(url_for("rotas.index"))
