# Sistema de Gestão de Produtos - DS1

## Descrição

Sistema web desenvolvido em Flask para cadastrar, consultar, editar e excluir produtos. Os dados são armazenados em um banco SQLite usando Flask-SQLAlchemy. Cada produto pertence a uma categoria, formando um relacionamento de um para muitos (1:N).

## Tecnologias utilizadas

- Python
- Flask
- Flask-SQLAlchemy
- SQLite
- HTML e CSS
- Git e GitHub

## Estrutura de pastas

```text
avaliacao_flask_ds1/
├── app.py
├── models.py
├── routes.py
├── requirements.txt
├── README.md
├── .gitignore
├── templates/
│   ├── base.html
│   ├── index.html
│   └── editar.html
└── static/
    └── uploads/
        └── padrao.png
```

## Como executar localmente

1. Instale o Python.
2. Abra a pasta do projeto no VS Code.
3. Crie e ative um ambiente virtual:

   **Windows PowerShell**
   ```powershell
   python -m venv venv
   .\venv\Scripts\Activate.ps1
   ```

4. Instale as dependências:
   ```bash
   python -m pip install -r requirements.txt
   ```

5. Execute o projeto:
   ```bash
   python app.py
   ```

6. Abra no navegador o endereço informado no terminal, normalmente `http://127.0.0.1:5000`.

O banco `produtos.db` é criado automaticamente na primeira execução. Também são inseridas três categorias iniciais: Eletrônicos, Informática e Acessórios.

## Funcionalidades

- Cadastro de produtos com nome, preço, categoria e foto opcional.
- Uso de `padrao.png` quando nenhuma foto é enviada.
- Validação de nome, preço, categoria e extensão de imagem.
- Pesquisa por nome, com ordenação alfabética.
- Edição de nome, preço, categoria e foto.
- Exclusão do produto e remoção da foto associada, preservando `padrao.png`.
- Relacionamento 1:N entre Categoria e Produto.

## Comandos Git utilizados

Execute os comandos no terminal, dentro da pasta do projeto. Substitua o endereço pelo link do seu repositório público no GitHub.

```bash
git init
```
Inicializa um repositório Git na pasta do projeto.

```bash
git status
```
Mostra os arquivos modificados e os arquivos que ainda não foram adicionados.

```bash
git add .
```
Adiciona os arquivos do projeto à área de preparação. O `.gitignore` impede o envio de arquivos desnecessários, como o banco local e o ambiente virtual.

```bash
git commit -m "Primeira versão do sistema de gestão"
```
Registra uma versão dos arquivos no histórico do Git.

```bash
git branch -M main
```
Define o nome da branch principal como `main`.

```bash
git remote add origin https://github.com/SEU-USUARIO/SEU-REPOSITORIO.git
```
Conecta o repositório local ao repositório criado no GitHub.

```bash
git push -u origin main
```
Envia os arquivos para o GitHub e configura a branch remota padrão.

## Observação

A imagem `static/uploads/padrao.png` é a imagem utilizada quando o produto não possui foto. As extensões permitidas neste projeto são PNG, JPG, JPEG e GIF. Se a lista de extensões ensinada em aula for diferente, ajuste a variável `EXTENSOES_PERMITIDAS` em `routes.py`.
