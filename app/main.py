# app/main.py
import streamlit as st
import sys
import os

# Adiciona o diretório raiz ao path
sys.path.append(os.path.abspath(os.path.join(os.path.dirname(__file__), '..')))

st.set_page_config(page_title="Auredo Coffee Smart Retail", layout="wide")

# --- ESTADO GLOBAL ---
if 'model_loaded' not in st.session_state:
    try:
        from src.model_trainer import load_model_safely
        st.session_state.model = load_model_safely("xgboost", ['hour', 'day_of_week', 'price_vs_rolling_mean'])
        st.session_state.model_loaded = True
    except FileNotFoundError:
        st.warning("Nenhum modelo treinado encontrado na pasta registry. O app rodará com dados simulados.")
        st.session_state.model_loaded = False
    except Exception as e:
        st.error(f"Erro ao carregar o modelo: {e}. Algumas funcionalidades estão desativadas.")
        st.session_state.model_loaded = False

# --- NAVEGAÇÃO (P2.1) ---
tabs = st.tabs(["Home", "Previsão", "Estoque", "Validação", "Escala", "Tributário"])

with tabs[0]:
    from app.components import home
    home.render()
    
with tabs[1]:
    if st.session_state.model_loaded:
        from app.components import tab_previsao
        tab_previsao.render()
    else:
        st.warning("Previsão indisponível porque o modelo não carregou.")

with tabs[2]:
    from app.components import tab_analise
    tab_analise.render()

with tabs[3]:
    if st.session_state.model_loaded:
        from app.components import tab_estoque
        tab_estoque.render()
    else:
        st.warning("Estoque indisponível porque o modelo não carregou.")

with tabs[4]:
    from app.components import tab_validacao
    tab_validacao.render()

with tabs[5]:
    from app.components import tab_escala
    tab_escala.render()

with tabs[6]:
    from app.components import tab_tributario
    tab_tributario.render()