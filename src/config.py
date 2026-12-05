import os
from pathlib import Path

from dotenv import load_dotenv
from sqlalchemy import create_engine
from sqlalchemy.engine import URL

RAIZ = Path(__file__).resolve().parent.parent
load_dotenv(RAIZ / ".env")

CSV = RAIZ / "data" / "data.csv"
MODELO = RAIZ / "modelo" / "kmeans_rfm.joblib"
SAIDAS = RAIZ / "outputs"
FEATURES = ["recencia", "frequencia", "valor"]
SEED = 42

MYSQL = {
    "host": os.getenv("MYSQL_HOST", "localhost"),
    "port": int(os.getenv("MYSQL_PORT", "3306")),
    "username": os.getenv("MYSQL_USER", "root"),
    "password": os.getenv("MYSQL_PASSWORD", ""),
    "database": os.getenv("MYSQL_DB", "clientes"),
}


def get_engine(com_banco=True):
    """Engine SQLAlchemy -> MySQL. com_banco=False conecta sem selecionar o schema (usado para criá-lo)."""
    dados = dict(MYSQL)
    if not com_banco:
        dados.pop("database")
    url = URL.create("mysql+pymysql", query={"charset": "utf8mb4"}, **dados)
    return create_engine(url, pool_pre_ping=True)
