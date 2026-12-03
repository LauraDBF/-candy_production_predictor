# src/pipeline.py
import pandas as pd
import numpy as np

def build_features(df: pd.DataFrame) -> pd.DataFrame:
    """Constrói as features para o modelo. Função pura (sem I/O)."""
    df_feat = df.copy()
    
    # 1. Features temporais (P1.7)
    # Certifique-se que a coluna de data está no formato datetime
    df_feat['timestamp'] = pd.to_datetime(df_feat['timestamp'])
    df_feat['hour'] = df_feat['timestamp'].dt.hour
    df_feat['day_of_week'] = df_feat['timestamp'].dt.dayofweek
    df_feat['is_weekend'] = df_feat['day_of_week'].isin([5, 6]).astype(int)
    
    # 2. Análise de Elasticidade/Variância de Preço (P1.6)
    # Exemplo simples: Preço médio do item na última semana vs preço atual
    # (Adapte conforme a necessidade do seu modelo)
    df_feat['price_vs_rolling_mean'] = df_feat.groupby('item_id')['price'].transform(
        lambda x: x / x.rolling(window=7, min_periods=1).mean()
    )
    
    # 3. Codificação de categorias
    # Se tiver colunas categóricas, faça o encoding aqui
    # df_feat = pd.get_dummies(df_feat, columns=['category'])
    
    return df_feat