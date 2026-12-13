# Sistema de Gestão de Produtos e Controle de Estoque - Avaliação DS1

Aplicação web desenvolvida em **Python** com **Flask** e **Flask-SQLAlchemy** para cadastro de produtos por categoria, movimentação de estoque (entradas e saídas) e consulta de histórico.

## Estrutura do Banco de Dados (3 Tabelas)

O banco relacional SQLite (`produtos.db`) é composto por três tabelas com relacionamentos `1:N`:

1. **`categorias` (`Categoria`)**
   - `id` (PK), `nome` (único)
   - Relacionamento `1:N` com `produtos`.
2. **`produtos` (`Produto`)**
   - `id` (PK), `nome`, `preco`, `estoque` (inteiro, padrão `0`), `imagem` (padrão `padrao.png`), `categoria_id` (FK -> `categorias.id`)
   - Relacionamento `1:N` com `movimentacoes`.
3. **`movimentacoes` (`Movimentacao`)**
   - `id` (PK), `produto_id` (FK -> `produtos.id`), `tipo` (`"Entrada"` ou `"Saída"`), `quantidade` (inteiro), `data_hora` (Data/Hora automática)

## Regras de Negócio e Funcionalidades

- **Controle de Estoque (`/movimentar`):**
  - **Entrada:** soma a quantidade informada ao `produto.estoque` atual.
  - **Saída:** subtrai a quantidade informada do `produto.estoque` atual.
  - **Trava de Segurança:** bloqueia o registro (`commit()`) e exibe uma *Flash Message* (`danger`) caso a quantidade seja menor ou igual a zero ou caso a quantidade de saída seja maior que o estoque disponível.
- **Indicador Visual (`/`):**
  - A listagem principal exibe a coluna **Estoque Atual** e destaca o valor em vermelho quando `estoque == 0`.
- **Histórico de Movimentações (`/historico`):**
  - Lista todas as movimentações em ordem decrescente (mais recentes primeiro), exibindo o nome do produto via relacionamento ORM (`m.produto.nome`), o tipo, a quantidade e a data/hora formatada (`dd/mm/aaaa HH:MM:SS`).

## Como Executar o Projeto

```bash
# Criar e ativar o ambiente virtual
python -m venv .venv
.venv\Scripts\activate

# Instalar as dependências
pip install -r requirements.txt

# Executar a aplicação
python app.py