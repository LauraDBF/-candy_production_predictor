# app/main.py
import streamlit as st
import sys
import os
import json

sys.path.append(os.path.abspath(os.path.join(os.path.dirname(__file__), '..')))
st.set_page_config(page_title="Auredo Coffee Smart Retail", layout="wide")

# Adiciona a Logo
BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
logo_path = os.path.join(BASE_DIR, "logo-cafeteria-Aufredo.png")
if os.path.exists(logo_path):
    st.logo(logo_path, size="large")

# --- ESTADO GLOBAL (Carrega o modelo) ---
if 'model_loaded' not in st.session_state:
    try:
        from src.model_trainer import load_model_safely, MODELS_DIR
        if os.path.exists(MODELS_DIR):
            files = [f for f in os.listdir(MODELS_DIR) if f.endswith('.json')]
            if files:
                latest_json = sorted(files)[-1]
                with open(os.path.join(MODELS_DIR, latest_json), 'r') as f:
                    metadata = json.load(f)
                features_esperadas = metadata.get('features', [])
                st.session_state.model = load_model_safely("xgboost", features_esperadas)
                st.session_state.model_loaded = True
            else:
                st.session_state.model_loaded = False
        else:
            st.session_state.model_loaded = False
    except Exception as e:
        st.sidebar.error(f"Erro ao carregar o modelo: {e}")
        st.session_state.model_loaded = False

# --- NAVEGAÇÃO LATERAL MODERNA ---
with st.sidebar:
    st.markdown("### Navegação")
    
    # Inicializa a página atual no estado da sessão se não existir
    if 'current_page' not in st.session_state:
        st.session_state.current_page = "Home"
        
    # Cria os botões. Se um for clicado, atualiza a página atual.
    if st.button("🏠 Home", use_container_width=True): st.session_state.current_page = "Home"
    if st.button("🔬 Análise", use_container_width=True): st.session_state.current_page = "Análise"
    if st.button("📈 Previsão", use_container_width=True): st.session_state.current_page = "Previsão"
    if st.button("📦 Estoque", use_container_width=True): st.session_state.current_page = "Estoque"
    if st.button("⚙️ Validação", use_container_width=True): st.session_state.current_page = "Validação"
    if st.button("📅 Escala", use_container_width=True): st.session_state.current_page = "Escala"
    if st.button("💰 Tributário", use_container_width=True): st.session_state.current_page = "Tributário"

# --- ROTEAMENTO DAS PÁGINAS ---
pagina = st.session_state.current_page

if pagina == "Home":
    from app.components import home
    home.render()

elif pagina == "Análise":
    from app.components import tab_analise
    tab_analise.render()

elif pagina == "Previsão":
    if st.session_state.model_loaded:
        from app.components import tab_previsao
        tab_previsao.render()
    else:
        st.warning("⚠️ Previsão indisponível: modelo não encontrado ou inválido.")

elif pagina == "Estoque":
    from app.components import tab_estoque
    tab_estoque.render()

elif pagina == "Validação":
    from app.components import tab_validacao
    tab_validacao.render()

elif pagina == "Escala":
    from app.components import tab_escala
    tab_escala.render()

elif pagina == "Tributário":
    from app.components import tab_tributario
    tab_tributario.render()