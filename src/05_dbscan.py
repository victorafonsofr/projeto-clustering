"""Extra: comparação K-Means x DBSCAN (centroide vs densidade, outliers)."""
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
from sklearn.cluster import DBSCAN
from sklearn.decomposition import PCA
from sklearn.metrics import silhouette_score
from sklearn.preprocessing import StandardScaler
from config import FEATURES, SAIDAS, SEED, get_engine

SAIDAS.mkdir(exist_ok=True)
rfm = pd.read_sql("SELECT * FROM rfm", get_engine())
rfm[FEATURES] = rfm[FEATURES].astype(float)
X = StandardScaler().fit_transform(np.log1p(rfm[FEATURES]))

# eps/min_samples são sensíveis: teste valores e relate no artigo
for eps in (0.3, 0.5, 0.8):
    lab = DBSCAN(eps=eps, min_samples=10).fit_predict(X)
    n = len(set(lab)) - (1 if -1 in lab else 0)
    ruido = (lab == -1).mean() * 100
    sil = silhouette_score(X[lab != -1], lab[lab != -1]) if n > 1 else float("nan")
    print(f"eps={eps}: {n} clusters | {ruido:.1f}% ruído | silhueta (sem ruído)={sil:.3f}")

lab = DBSCAN(eps=0.5, min_samples=10).fit_predict(X)
pts = PCA(n_components=2, random_state=SEED).fit_transform(X)
plt.figure(figsize=(7, 5))
plt.scatter(pts[:, 0], pts[:, 1], c=lab, cmap="tab10", s=8)
plt.title("DBSCAN (eps=0.5, min_samples=10) — rótulo -1 = outlier")
plt.tight_layout(); plt.savefig(SAIDAS / "dbscan_pca.png", dpi=150); plt.close()
