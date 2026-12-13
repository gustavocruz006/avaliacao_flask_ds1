import os
import uuid

from flask import render_template, request, redirect, flash, url_for, Blueprint, current_app
from werkzeug.utils import secure_filename
from extensions import db
from models import Produto, Categoria, Movimentacao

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
            return redirect(url_for("rotas.editar", id=id))

        try:
            preco = float(preco_texto)
        except (TypeError, ValueError):
            flash("Informe um preço válido.", "danger")
            return redirect(url_for("rotas.editar", id=id))

        if preco <= 0:
            flash("O preço deve ser maior que zero.", "danger")
            return redirect(url_for("rotas.editar", id=id))

        categoria = db.session.get(Categoria, categoria_id) if categoria_id.isdigit() else None
        if categoria is None:
            flash("Selecione uma categoria válida.", "danger")
            return redirect(url_for("rotas.editar", id=id))

        imagem_antiga = produto.imagem
        nova_imagem = None
        if arquivo and arquivo.filename:
            if not extensao_permitida(arquivo.filename):
                flash("Formato de imagem inválido. Use PNG, JPG, JPEG ou GIF.", "danger")
                return redirect(url_for("rotas.editar", id=id))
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


@rotas.route("/movimentar", methods=["GET", "POST"])
def movimentar():
    produtos = Produto.query.order_by(Produto.nome.asc()).all()

    if request.method == "POST":
        produto_id_texto = request.form.get("produto_id", "").strip()
        tipo = request.form.get("tipo", "").strip()
        quantidade_texto = request.form.get("quantidade", "").strip()

        produto = db.session.get(Produto, produto_id_texto) if produto_id_texto.isdigit() else None
        if produto is None:
            flash("Selecione um produto válido.", "danger")
            return redirect(url_for("rotas.movimentar"))

        try:
            quantidade = int(quantidade_texto)
        except (TypeError, ValueError):
            flash("Informe uma quantidade inteira válida.", "danger")
            return redirect(url_for("rotas.movimentar"))

        if quantidade <= 0:
            flash("A quantidade deve ser maior que zero.", "danger")
            return redirect(url_for("rotas.movimentar"))

        estoque_atual = produto.estoque if produto.estoque is not None else 0

        if tipo == "Entrada":
            produto.estoque = estoque_atual + quantidade
        elif tipo == "Saída":
            if quantidade > estoque_atual:
                flash(
                    f"Estoque insuficiente para saída! Disponível: {estoque_atual}.",
                    "danger"
                )
                return redirect(url_for("rotas.movimentar"))
            produto.estoque = estoque_atual - quantidade
        else:
            flash("Selecione 'Entrada' ou 'Saída'.", "danger")
            return redirect(url_for("rotas.movimentar"))

        movimentacao = Movimentacao(
            produto_id=produto.id,
            tipo=tipo,
            quantidade=quantidade
        )
        db.session.add(movimentacao)
        db.session.commit()

        flash(f"{tipo} de {quantidade} unidade(s) registrada com sucesso!", "success")
        return redirect(url_for("rotas.index"))

    return render_template("movimentar.html", produtos=produtos)


@rotas.route("/historico")
def historico():
    movimentacoes = Movimentacao.query.order_by(
        Movimentacao.data_hora.desc(),
        Movimentacao.id.desc()
    ).all()
    return render_template("historico.html", movimentacoes=movimentacoes)