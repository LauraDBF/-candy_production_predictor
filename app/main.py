import sys
from pathlib import Path
sys.path.append(str(Path(__file__).resolve().parent.parent))

import streamlit as st
import pandas as pd
from src.database import read_dataframe
from src.mock_ingestion import simulate_new_day
from src.model_trainer import train_all_models

# Importando nossos novos componentes
from app.components.home import render_home
from app.components.tab_validacao import render_tab_validacao
from app.components.tab_previsao import render_tab_previsao
from app.components.tab_estoque import render_tab_estoque
from app.components.tab_escala import render_tab_escala
from app.components.tab_tributario import render_tab_tributario

# --- Configuração da Página e CSS (Mantido igual ao anterior que funcionou) ---
st.set_page_config(page_title="Smart Retail | Aufredo", layout="wide", page_icon="☕")

st.markdown("""
    <style>
    @import url('https://fonts.googleapis.com/css2?family=Inter:wght@400;600;700&display=swap');
    html, body, [class*="css"] { font-family: 'Inter', sans-serif; }
    .stApp { background-color: #F8F6F0; }
    p, li, span, label { color: #1A1A1A !important; }
    [data-testid="stSidebar"] { background-color: #5C4A3D; }
    [data-testid="stSidebar"] p, [data-testid="stSidebar"] span { color: #FFFFFF !important; font-weight: 500; }
    h1, h2, h3 { color: #2C2C2C !important; font-weight: 700; margin-bottom: 15px;}
    .stTabs [data-baseweb="tab-list"] { gap: 15px; background-color: #E8E4DA; padding: 5px; border-radius: 8px; }
    .stTabs [data-baseweb="tab"] { background-color: transparent; color: #5C4A3D; font-weight: 600; font-size: 1.05rem; padding: 10px 20px; border-radius: 6px; }
    .stTabs [aria-selected="true"] { background-color: #FFFFFF !important; color: #5C4A3D !important; box-shadow: 0 2px 4px rgba(0,0,0,0.1); font-weight: 700 !important; }
    [data-testid="stMetric"] { background-color: #FFFFFF; padding: 20px; border-radius: 12px; box-shadow: 0 4px 10px rgba(0,0,0,0.08); border-top: 4px solid #8B7355; }
    [data-testid="stMetricLabel"] { font-size: 1.1rem !important; color: #4A4A4A !important; font-weight: 600 !important; }
    [data-testid="stMetricValue"] { color: #2C2C2C !important; font-weight: 700 !important; font-size: 1.8rem !important; }
    .insight-box { background-color: #E8F4F8; border-left: 5px solid #2980B9; padding: 15px; border-radius: 5px; margin-bottom: 20px; color: #1A1A1A !important; }
    div[data-testid="stMarkdownContainer"] p { color: #1A1A1A !important; }
    </style>
""", unsafe_allow_html=True)

# --- Navegação ---
if 'pagina_atual' not in st.session_state:
    st.session_state.pagina_atual = 'Home'

with st.sidebar:
    logo_path = Path(__file__).resolve().parent.parent / "logo-cafeteria-Aufredo.png"
    if logo_path.exists(): st.image(str(logo_path), use_container_width=True)
    else: st.title("☕ Aufredo")
    
    st.markdown("---")
    if st.button("🏠 Home", use_container_width=True): 
        st.session_state.pagina_atual = 'Home'; st.rerun()
    if st.button("📊 Dashboard Preditivo", use_container_width=True): 
        st.session_state.pagina_atual = 'Dashboard'; st.rerun()
    st.markdown("---")
    
    if st.button("🔄 Simular Novo Dia (ERP)", use_container_width=True):
        with st.spinner("Processando..."):
            simulate_new_day()
            train_all_models()
            st.success("Atualizado!")
            st.rerun()

# --- Roteamento ---
if st.session_state.pagina_atual == 'Home':
    render_home()
else:
    st.title("Dashboard Preditivo e Operacional")
    
    # Carrega dados base
    df_hist = read_dataframe('historical_sales')
    df_pred = read_dataframe('predictions')
    
    if df_hist.empty or df_pred.empty:
        st.error("Dados insuficientes. Execute o pipeline (`python -m src.pipeline`).")
    else:
        df_hist['ds'] = pd.to_datetime(df_hist['ds'], format='mixed') #alterado para conseguir a data correta
        df_pred['ds'] = pd.to_datetime(df_pred['ds'], format='mixed')
        data_hoje = df_hist['ds'].max()
        modelos_disponiveis = df_pred['model_name'].unique().tolist()

        # Criação das Abas e chamada dos módulos
        tabs = st.tabs([
            "🎯 Validação do Modelo", "📈 Previsão de Demanda", "📦 Inteligência de Estoque", 
            "👥 Otimização de Escala", "💰 Impacto Tributário"
        ])

        with tabs[0]:
            render_tab_validacao()
        with tabs[1]:
            render_tab_previsao(df_hist, df_pred, modelos_disponiveis, data_hoje)
        with tabs[2]:
            render_tab_estoque(df_pred, modelos_disponiveis, data_hoje)
        with tabs[3]:
            render_tab_escala()
        with tabs[4]:
            render_tab_tributario(df_pred, modelos_disponiveis, data_hoje)