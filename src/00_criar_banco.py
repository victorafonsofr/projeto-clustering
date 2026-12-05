"""Cria o banco e as tabelas (DDL explícito: tipos, chaves e índices)."""
from sqlalchemy import text
from config import MYSQL, get_engine

with get_engine(com_banco=False).begin() as con:
    con.execute(text(f"CREATE DATABASE IF NOT EXISTS `{MYSQL['database']}` "
                     "CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci"))

DDL = [
    "DROP TABLE IF EXISTS cliente_segmento",
    "DROP TABLE IF EXISTS rfm",
    "DROP TABLE IF EXISTS vendas",
    "DROP TABLE IF EXISTS vendas_raw",
    # dados brutos, exatamente como vêm do CSV (cliente_id e descricao aceitam NULL)
    """CREATE TABLE vendas_raw (
        fatura       VARCHAR(20)   NOT NULL,
        produto      VARCHAR(20)   NOT NULL,
        descricao    VARCHAR(255)  NULL,
        quantidade   INT           NOT NULL,
        data_fatura  DATETIME      NOT NULL,
        preco_unit   DECIMAL(10,2) NOT NULL,
        cliente_id   BIGINT        NULL,
        pais         VARCHAR(60)   NOT NULL
    ) ENGINE=InnoDB""",
    # dados limpos, preenchidos via INSERT ... SELECT em 01_carga.py
    """CREATE TABLE vendas (
        id           BIGINT AUTO_INCREMENT PRIMARY KEY,
        fatura       VARCHAR(20)   NOT NULL,
        produto      VARCHAR(20)   NOT NULL,
        quantidade   INT           NOT NULL,
        data_fatura  DATETIME      NOT NULL,
        preco_unit   DECIMAL(10,2) NOT NULL,
        cliente_id   BIGINT        NOT NULL,
        pais         VARCHAR(60)   NOT NULL,
        INDEX idx_vendas_cliente (cliente_id),
        INDEX idx_vendas_fatura  (fatura)
    ) ENGINE=InnoDB""",
    """CREATE TABLE rfm (
        cliente_id  BIGINT        NOT NULL PRIMARY KEY,
        recencia    INT           NOT NULL,
        frequencia  INT           NOT NULL,
        valor       DECIMAL(14,2) NOT NULL
    ) ENGINE=InnoDB""",
    """CREATE TABLE cliente_segmento (
        cliente_id  BIGINT NOT NULL PRIMARY KEY,
        cluster_id  INT    NOT NULL
    ) ENGINE=InnoDB""",
]
with get_engine().begin() as con:
    for cmd in DDL:
        con.execute(text(cmd))
print(f"Banco '{MYSQL['database']}' e tabelas criados.")
