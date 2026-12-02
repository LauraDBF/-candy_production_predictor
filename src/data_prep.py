import pandas as pd
from pathlib import Path
from src.database import save_dataframe

def prepare_initial_data() -> None:
    """Lê o index_1.csv, agrega por dia e salva no SQLite."""
    # Define o caminho para a pasta data/raw
    base_dir = Path(__file__).resolve().parent.parent
    file_path = base_dir / "data" / "raw" / "index_1.csv"
    
    if not file_path.exists():
        print(f"Erro: Arquivo {file_path} não encontrado. Verifique a pasta data/raw.")
        return

    print("Lendo dados brutos...")
    df = pd.read_csv(file_path)
    
    # Tratamento de datas e valores nulos
    df['datetime'] = pd.to_datetime(df['datetime'], errors='coerce')
    df = df.dropna(subset=['datetime', 'money'])

    # Agregação diária: Soma do faturamento por dia
    df['ds'] = df['datetime'].dt.normalize() # Zera as horas para agrupar por dia
    df_agg = df.groupby('ds')['money'].sum().reset_index()
    
    # Renomeia para o padrão do Prophet
    df_agg.rename(columns={'money': 'y'}, inplace=True)
    
    # Ordena por data
    df_agg = df_agg.sort_values('ds').reset_index(drop=True)
    
    # Salva no banco
    save_dataframe(df_agg, 'historical_sales')
    print(f"Dados históricos processados e salvos no SQLite. Total de dias: {len(df_agg)}")