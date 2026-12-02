
import sqlite3
from pandas import DataFrame


def create_tables(conn: sqlite3.Connection):
    conn.execute('''
        CREATE TABLE IF NOT EXISTS historical_sales (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            date TEXT NOT NULL,
            sales REAL NOT NULL
        )
    ''')
    
    conn.execute('''
        CREATE TABLE IF NOT EXISTS new_sales (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            date TEXT NOT NULL,
            sales REAL NOT NULL
        )
    ''')

    conn.execute('''
        CREATE TABLE IF NOT EXISTS predictions (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            date TEXT NOT NULL,
            forecasted_sales REAL NOT NULL
        )
    ''')
    
    conn.commit()


def to_sql(df: DataFrame, table_name: str, conn: sqlite3.Connection):
    df.to_sql(table_name, con=conn, if_exists='replace', index=False)


def read_from_sql(conn: sqlite3.Connection, table_name: str) -> DataFrame:
    return pd.read_sql_query(f"SELECT * FROM {table_name}", conn)