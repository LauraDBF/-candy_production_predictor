# src/data_loader.py
import pandas as pd
import streamlit as st
import os

BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))

@st.cache_data
def load_real_data():
    """Carrega os dados reais do CSV index_1.csv."""
    csv_path = os.path.join(BASE_DIR, "data", "raw", "index_1.csv")
    
    try:
        df = pd.read_csv(csv_path)
        
        # Converter colunas de data para datetime (essencial para gráficos)
        df['date'] = pd.to_datetime(df['date'])
        df['datetime'] = pd.to_datetime(df['datetime'])
        
        # Tratar a coluna 'card' (nulos = pagamento em dinheiro)
        df['payment_method'] = df['card'].apply(lambda x: 'Card' if pd.notnull(x) else 'Cash')
        
        # Extrair hora para análise de horário de pico
        df['hour'] = df['datetime'].dt.hour
        df['day_of_week'] = df['datetime'].dt.day_name() # Ex: 'Monday', 'Tuesday'
        
        return df
    except FileNotFoundError:
        st.error(f"Arquivo não encontrado no caminho: {csv_path}")
        return pd.DataFrame()