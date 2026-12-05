# Segmentação de clientes com aprendizado não supervisionado (RFM + K-Means) — MySQL

Projeto final — Banco de Dados II (UFU). Tema: Aprendizado de Máquina Não Supervisionado.

## Requisitos
- Python 3.10+
- MySQL 8 em execução (testado também em MariaDB 10.11)

## Setup
```bash
python -m venv venv && source venv/bin/activate   # Windows: venv\Scripts\activate
pip install -r requirements.txt
cp .env.example .env                              # Windows: copy .env.example .env
# edite o .env com usuário/senha do seu MySQL
```
Baixe o *Online Retail* (https://www.kaggle.com/datasets/vijayuv/onlineretail) e salve como `data/data.csv`
(colunas: InvoiceNo, StockCode, Description, Quantity, InvoiceDate, UnitPrice, CustomerID, Country).

## Execução (a partir de `src/`)
```bash
python 00_criar_banco.py    # cria o banco e as tabelas (DDL com tipos, PKs e índices)
python 01_carga.py          # CSV -> vendas_raw (em lotes) -> vendas (limpeza via INSERT ... SELECT)
python 02_rfm.py            # tabela rfm (recência, frequência, valor) via SQL
python 03_modelo.py         # log1p + scaler + k (cotovelo/silhueta) + K-Means  (opcional: 03_modelo.py 4)
python 04_predicao.py --recencia 15 --frequencia 8 --valor 1200 --cliente-id 99999
python 05_dbscan.py         # extra: comparação com DBSCAN
```
Gráficos e perfis saem em `outputs/`; o modelo em `modelo/`.

## Modelo de dados
`vendas_raw` (bruto) -> `vendas` (limpo) -> `rfm` (1 linha por cliente) -> `cliente_segmento` (cluster_id por cliente).

Sem o dataset real, `python gerar_dados_teste.py` cria dados sintéticos só para testar o pipeline.
