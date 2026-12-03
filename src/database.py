# src/database.py
import sqlite3
import os
from contextlib import contextmanager

DB_PATH = os.path.join("data", "local_db", "coffee_sales.db")

@contextmanager
def get_db_connection():
    """Context manager para garantir que a conexão seja fechada corretamente."""
    conn = None
    try:
        conn = sqlite3.connect(DB_PATH)
        # Retorna linhas como dicionários para facilitar o uso no pandas
        conn.row_factory = sqlite3.Row 
        yield conn
    except sqlite3.Error as e:
        print(f"Erro no banco de dados: {e}")
        raise
    finally:
        if conn:
            conn.close()

def load_data(query: str) -> "pd.DataFrame":
    import pandas as pd
    with get_db_connection() as conn:
        return pd.read_sql_query(query, conn)