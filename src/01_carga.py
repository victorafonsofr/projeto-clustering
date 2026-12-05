"""CSV -> vendas_raw (carga em lotes) -> vendas (limpeza em SQL)."""
import pandas as pd
from sqlalchemy import text
from config import CSV, get_engine

engine = get_engine()

df = pd.read_csv(CSV, encoding="ISO-8859-1", dtype={"InvoiceNo": str, "StockCode": str})
df = df.rename(columns={
    "InvoiceNo": "fatura", "StockCode": "produto", "Description": "descricao",
    "Quantity": "quantidade", "InvoiceDate": "data_fatura",
    "UnitPrice": "preco_unit", "CustomerID": "cliente_id", "Country": "pais",
})
df["data_fatura"] = pd.to_datetime(df["data_fatura"])
df["cliente_id"] = df["cliente_id"].astype("Int64")                    # float com NaN -> inteiro anulável
df["descricao"] = df["descricao"].str.slice(0, 255)
df = df.astype(object).where(df.notna(), None)                         # NaN -> NULL

# if_exists="append": a tabela já existe (criada em 00_criar_banco.py com tipos e chaves)
df.to_sql("vendas_raw", engine, if_exists="append", index=False, chunksize=5000, method="multi")

with engine.begin() as con:
    con.execute(text("TRUNCATE TABLE vendas"))
    con.execute(text("""
        INSERT INTO vendas (fatura, produto, quantidade, data_fatura, preco_unit, cliente_id, pais)
        SELECT fatura, produto, quantidade, data_fatura, preco_unit, cliente_id, pais
        FROM vendas_raw
        WHERE cliente_id IS NOT NULL          -- sem cliente não há o que segmentar
          AND fatura NOT LIKE 'C%'            -- 'C' = cancelamento/devolução
          AND quantidade > 0
          AND preco_unit > 0
    """))
    antes = con.execute(text("SELECT COUNT(*) FROM vendas_raw")).scalar()
    depois = con.execute(text("SELECT COUNT(*) FROM vendas")).scalar()
print(f"Linhas antes da limpeza: {antes} | depois: {depois} | removidas: {antes - depois}")
