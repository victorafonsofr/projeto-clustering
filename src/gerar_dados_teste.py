"""Gera um CSV sintético no formato do Online Retail (apenas para testar o pipeline).
Para o trabalho, use o dataset real do Kaggle em data/data.csv."""
import numpy as np
import pandas as pd
from config import CSV

rng = np.random.default_rng(42)
linhas = []
perfis = [  # (nº clientes, média de compras, qtd por item, preço, recência máx em dias)
    (300, 2, 6, 3.0, 300),
    (200, 8, 10, 4.0, 60),
    (60, 30, 20, 6.0, 15),
]
cid, fatura = 12000, 500000
for n, compras, qtd, preco, rec in perfis:
    for _ in range(n):
        cid += 1
        ultima = rng.integers(0, rec + 1)
        for _ in range(max(1, rng.poisson(compras))):
            fatura += 1
            data = pd.Timestamp("2011-12-09") - pd.Timedelta(days=int(ultima + rng.integers(0, 330)))
            for _ in range(rng.integers(1, 6)):
                linhas.append([str(fatura), f"P{rng.integers(1000, 1100)}", "ITEM", int(max(1, rng.poisson(qtd))),
                               data.strftime("%m/%d/%Y %H:%M"), round(float(preco * rng.uniform(.5, 1.5)), 2),
                               float(cid), "United Kingdom"])
# sujeira típica: cancelamentos e linhas sem cliente
linhas.append(["C999999", "P1000", "ITEM", -3, "12/01/2011 10:00", 2.5, 12001.0, "United Kingdom"])
linhas.append(["999998", "P1000", "ITEM", 2, "12/01/2011 10:00", 2.5, np.nan, "United Kingdom"])
cols = ["InvoiceNo", "StockCode", "Description", "Quantity", "InvoiceDate", "UnitPrice", "CustomerID", "Country"]
CSV.parent.mkdir(exist_ok=True)
pd.DataFrame(linhas, columns=cols).to_csv(CSV, index=False, encoding="ISO-8859-1")
print(f"{len(linhas)} linhas sintéticas em {CSV}")
