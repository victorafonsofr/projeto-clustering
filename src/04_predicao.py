"""Opção 1: atribui um cliente NOVO a um segmento (centroide mais próximo).
Uso: python 04_predicao.py --recencia 15 --frequencia 8 --valor 1200 [--cliente-id 99999]"""
import argparse
import joblib
import numpy as np
import pandas as pd
from sqlalchemy import text
from config import MODELO, get_engine

p = argparse.ArgumentParser()
p.add_argument("--recencia", type=float, required=True, help="dias desde a última compra")
p.add_argument("--frequencia", type=float, required=True, help="nº de compras")
p.add_argument("--valor", type=float, required=True, help="total gasto")
p.add_argument("--cliente-id", type=int, help="se informado, grava o resultado em cliente_segmento")
a = p.parse_args()

m = joblib.load(MODELO)
novo = pd.DataFrame([[a.recencia, a.frequencia, a.valor]], columns=m["features"])
novo_scaled = m["scaler"].transform(np.log1p(novo))   # mesmo pipeline do treino: log1p -> scaler.transform
cluster = int(m["kmeans"].predict(novo_scaled)[0])
dist = np.linalg.norm(m["kmeans"].cluster_centers_ - novo_scaled, axis=1)
print(f"Cliente pertence ao cluster {cluster} (distância ao centroide: {dist[cluster]:.2f})")

engine = get_engine()
print(pd.read_sql(text("""
    SELECT s.cluster_id, ROUND(AVG(r.recencia),1) AS recencia_media,
           ROUND(AVG(r.frequencia),1) AS frequencia_media, ROUND(AVG(r.valor),2) AS valor_medio
    FROM cliente_segmento s JOIN rfm r USING (cliente_id)
    WHERE s.cluster_id = :c GROUP BY s.cluster_id"""), engine, params={"c": cluster}).to_string(index=False))

if a.cliente_id is not None:
    with engine.begin() as con:
        con.execute(text("REPLACE INTO cliente_segmento (cliente_id, cluster_id) VALUES (:id, :c)"),
                    {"id": a.cliente_id, "c": cluster})
    print(f"Cliente {a.cliente_id} gravado em cliente_segmento.")
