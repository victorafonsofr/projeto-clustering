"""Escala + escolha de k (cotovelo e silhueta) + K-Means + gravação no banco."""
import sys
import joblib
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
from sklearn.cluster import KMeans
from sklearn.decomposition import PCA
from sklearn.metrics import davies_bouldin_score, silhouette_score
from sklearn.preprocessing import StandardScaler
from sqlalchemy import text
from config import FEATURES, MODELO, SAIDAS, SEED, get_engine

SAIDAS.mkdir(exist_ok=True)
MODELO.parent.mkdir(exist_ok=True)

engine = get_engine()
rfm = pd.read_sql("SELECT * FROM rfm", engine)
rfm[FEATURES] = rfm[FEATURES].astype(float)   # DECIMAL do MySQL -> float

# RFM é muito assimétrico: log1p antes de escalar evita um cluster gigante + vários minúsculos
X_log = np.log1p(rfm[FEATURES])
scaler = StandardScaler()
X = scaler.fit_transform(X_log)

# --- escolha de k ---
ks = range(2, 9)
inercia, silhueta = [], []
for k in ks:
    km = KMeans(n_clusters=k, n_init=10, random_state=SEED).fit(X)
    inercia.append(km.inertia_)
    silhueta.append(silhouette_score(X, km.labels_, sample_size=5000, random_state=SEED))
    print(f"k={k}  inércia={km.inertia_:.1f}  silhueta={silhueta[-1]:.3f}")

fig, ax = plt.subplots(1, 2, figsize=(10, 4))
ax[0].plot(list(ks), inercia, "o-"); ax[0].set(title="Método do cotovelo", xlabel="k", ylabel="Inércia")
ax[1].plot(list(ks), silhueta, "o-"); ax[1].set(title="Coeficiente de silhueta", xlabel="k", ylabel="Silhueta")
plt.tight_layout(); plt.savefig(SAIDAS / "escolha_k.png", dpi=150); plt.close()

# k pode ser forçado: python 03_modelo.py 4  (senão usa o de maior silhueta)
k = int(sys.argv[1]) if len(sys.argv) > 1 else list(ks)[int(np.argmax(silhueta))]
print(f"\nk escolhido: {k}")

# --- modelo final ---
km = KMeans(n_clusters=k, n_init=10, random_state=SEED).fit(X)
rfm["cluster_id"] = km.labels_
print(f"Silhueta={silhouette_score(X, km.labels_, sample_size=5000, random_state=SEED):.3f} | "
      f"Davies-Bouldin={davies_bouldin_score(X, km.labels_):.3f}")

joblib.dump({"scaler": scaler, "kmeans": km, "features": FEATURES}, MODELO)

# --- grava no banco ---
with engine.begin() as con:
    con.execute(text("TRUNCATE TABLE cliente_segmento"))
rfm[["cliente_id", "cluster_id"]].to_sql("cliente_segmento", engine, if_exists="append", index=False)

# --- PCA 2D ---
pts = PCA(n_components=2, random_state=SEED).fit_transform(X)
plt.figure(figsize=(7, 5))
sc = plt.scatter(pts[:, 0], pts[:, 1], c=km.labels_, cmap="tab10", s=8)
plt.legend(*sc.legend_elements(), title="Cluster")
plt.title("Clusters K-Means (PCA 2D)"); plt.xlabel("PC1"); plt.ylabel("PC2")
plt.tight_layout(); plt.savefig(SAIDAS / "clusters_pca.png", dpi=150); plt.close()

# --- perfil dos clusters via SQL (ponte ML <-> BD) ---
perfil = pd.read_sql("""
SELECT s.cluster_id,
       COUNT(*)                      AS clientes,
       ROUND(AVG(r.recencia), 1)     AS recencia_media,
       ROUND(AVG(r.frequencia), 1)   AS frequencia_media,
       ROUND(AVG(r.valor), 2)        AS valor_medio,
       ROUND(SUM(r.valor), 2)        AS receita_total,
       ROUND(AVG(r.valor / r.frequencia), 2) AS ticket_medio
FROM cliente_segmento s JOIN rfm r USING (cliente_id)
GROUP BY s.cluster_id ORDER BY valor_medio DESC;
""", engine)
print("\nPerfil dos clusters:\n", perfil.to_string(index=False))
perfil.to_csv(SAIDAS / "perfil_clusters.csv", index=False)
