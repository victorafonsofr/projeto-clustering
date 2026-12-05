from sqlalchemy import text
from config import get_engine

engine = get_engine()
with engine.begin() as con:
    con.execute(text("TRUNCATE TABLE cliente_segmento"))
    con.execute(text("DELETE FROM rfm"))
    con.execute(text("""
        INSERT INTO rfm (cliente_id, recencia, frequencia, valor)
        SELECT
          cliente_id,
          DATEDIFF((SELECT MAX(data_fatura) FROM vendas), MAX(data_fatura)) AS recencia,   -- dias desde a última compra
          COUNT(DISTINCT fatura)                                            AS frequencia, -- nº de compras
          ROUND(SUM(quantidade * preco_unit), 2)                            AS valor       -- total gasto
        FROM vendas
        GROUP BY cliente_id
    """))
    print("Clientes na tabela rfm:", con.execute(text("SELECT COUNT(*) FROM rfm")).scalar())
    print("Top 5 por valor (cliente_id, recencia, frequencia, valor):")
    for linha in con.execute(text("SELECT * FROM rfm ORDER BY valor DESC LIMIT 5")):
        print(" ", (*linha[:3], float(linha[3])))
