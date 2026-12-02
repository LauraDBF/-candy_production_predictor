import sqlite3
import pandas as pd
from pathlib import Path

# Define o caminho do banco de dados
DB_DIR = Path(__file__).resolve().parent.parent / "data" / "local_db"
DB_DIR.mkdir(parents=True, exist_ok=True)
DB_PATH = DB_DIR / "coffee_sales.db"

def get_connection() -> sqlite3.Connection:
    return sqlite3.connect(DB_PATH)

def save_dataframe(df: pd.DataFrame, table_name: str, if_exists: str = 'replace') -> None:
    with get_connection() as conn:
        df.to_sql(table_name, conn, if_exists=if_exists, index=False)

def read_dataframe(table_name: str) -> pd.DataFrame:
    with get_connection() as conn:
        try:
            return pd.read_sql(f"SELECT * FROM {table_name}", conn)
        except Exception:
            return pd.DataFrame()

def execute_query(query: str) -> None:
    with get_connection() as conn:
        cursor = conn.cursor()
        cursor.execute(query)
        conn.commit()