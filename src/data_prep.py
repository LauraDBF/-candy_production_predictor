# src/data_prep.py
import pandas as pd
import numpy as np

def remove_duplicates_by_card(df: pd.DataFrame, time_window_sec: int = 60) -> pd.DataFrame:
    """
    Remove transações duplicadas do mesmo card_id.
    Regra: Mesmo card_id, mesmo valor, com diferença de tempo < time_window_sec.
    """
    # ATENÇÃO: Ajuste 'card_id', 'amount' e 'timestamp' para os nomes reais das suas colunas
    df = df.sort_values(['card_id', 'timestamp'])
    
    # Calcula a diferença de tempo entre transações consecutivas do mesmo cartão
    df['time_diff'] = df.groupby('card_id')['timestamp'].diff().dt.total_seconds()
    
    # Marca duplicatas (mesmo valor e tempo muito próximo)
    duplicatas = (df['amount'].diff() == 0) & (df['time_diff'] < time_window_sec)
    
    return df[~duplicatas].drop(columns=['time_diff'])

def handle_outliers(df: pd.DataFrame, column: str, method: str = 'mad', threshold: float = 3.5) -> pd.DataFrame:
    """
    Trata outliers na coluna especificada usando MAD (Median Absolute Deviation).
    Pode ser ajustado para 'remove' ou 'winsorize'.
    """
    df_clean = df.copy()
    
    if method == 'mad':
        median = df_clean[column].median()
        mad = np.median(np.abs(df_clean[column] - median))
        
        if mad == 0:
            return df_clean # Evita divisão por zero
            
        # Calcula o Z-score modificado
        mod_z = 0.6745 * (df_clean[column] - median) / mad
        outliers = np.abs(mod_z) > threshold
        
        # Aqui escolhemos remover, mas você pode winsorizar (substituir pelos limites)
        df_clean = df_clean[~outliers]
        
    return df_clean

def clean_data(df: pd.DataFrame) -> pd.DataFrame:
    """Pipeline principal de limpeza."""
    print(f"Linhas originais: {len(df)}")
    df = remove_duplicates_by_card(df)
    print(f"Linhas após remover duplicatas: {len(df)}")
    # Aplique o handle_outliers nas colunas numéricas relevantes (ex: 'price', 'quantity')
    # df = handle_outliers(df, 'price')
    return df