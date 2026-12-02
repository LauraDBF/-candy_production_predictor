import numpy as np
import pandas as pd
from datetime import datetime
from src.database import read_dataframe, save_dataframe

def simulate_new_day() -> None:
    """Gera um dado fictício para hoje e adiciona ao banco."""
    df = read_dataframe('historical_sales')
    if df.empty:
        print("Erro: Banco vazio. Rode o data_prep primeiro.")
        return

    mean_sales = df['y'].mean()
    std_sales = df['y'].std()
    new_value = np.random.normal(mean_sales, std_sales)
    
    today = pd.to_datetime(datetime.now().date())
    
    new_data = pd.DataFrame({
        'ds': [today.strftime('%Y-%m-%d')], # Converte para string para o SQLite aceitar
        'y': [max(0, new_value)]
    })
    
    df_updated = pd.concat([df, new_data], ignore_index=True)
    df_updated = df_updated.drop_duplicates(subset=['ds'], keep='last')
    
    save_dataframe(df_updated, 'historical_sales')
    print(f"Simulação: Novo dia {today.date()} adicionado com venda de R$ {new_data['y'].iloc[0]:.2f}.")