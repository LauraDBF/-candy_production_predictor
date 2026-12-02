import streamlit as st

def render_home():
    st.title("Smart Retail Analytics")
    st.markdown("**by Aufredo Coffee**")
    st.markdown("""
    ### O Contexto de Negócio
    A cafeteria Aufredo precisa otimizar seu estoque e sua equipe de baristas. Para isso, construímos um pipeline de Ciência de Dados que ingere os dados históricos do ERP, treina modelos preditivos e entrega decisões acionáveis.
    
    ### Como funciona a Análise?
    1.  **Ingestão:** Os dados de vendas (data, hora, produto e valor) são lidos.
    2.  **Modelagem:** Dois modelos competem pela melhor previsão: *Prophet* (focado em sazonalidade) e *XGBoost* (focado em dias da semana e calendário).
    3.  **Ação:** A gestão acessa o Dashboard para saber quantos grãos comprar, como escalar a equipe e qual o impacto tributário.
    """)