# app/components/tab_validacao.py
import streamlit as st
import pandas as pd
import json
import os
from src.model_trainer import MODELS_DIR

def render():
    st.header("🔍 Validação Automatizada de Modelos")
    st.markdown("Comparação de métricas entre o modelo atual e o novo modelo gerado.")
    
    # --- Mock de dados (AJUSTE AQUI lendo do seu metadata.json) ---
    metricas_atuais = {
        "Modelo": "XGBoost v1.0.0",
        "Data Treino": "2026-11-15",
        "MAE": 0.15,
        "RMSE": 0.22,
        "R2": 0.85
    }

    metricas_novo = {
        "Modelo": "XGBoost v1.1.0",
        "Data Treino": "2026-12-03",
        "MAE": 0.12,
        "RMSE": 0.18,
        "R2": 0.89
    }

    # --- Exibição Comparativa ---
    col1, col2 = st.columns(2)
    with col1:
        st.subheader("Modelo em Produção")
        st.table(pd.DataFrame([metricas_atuais]).T.style.format(precision=4))
    
    with col2:
        st.subheader("Novo Modelo (Candidato)")
        st.table(pd.DataFrame([metricas_novo]).T.style.format(precision=4))
        
    # --- Lógica de Decisão de Promoção (P1.4) ---
    st.divider()
    st.subheader("Decisão de Promoção")
    
    # Critério: O novo modelo tem MAE e RMSE menores e R2 maior?
    melhora_mae = metricas_novo['MAE'] < metricas_atuais['MAE']
    melhora_rmse = metricas_novo['RMSE'] < metricas_atuais['RMSE']
    melhora_r2 = metricas_novo['R2'] > metricas_atuais['R2']
    
    if melhora_mae and melhora_rmse and melhora_r2:
        st.success("✅ O novo modelo é superior em todas as métricas. Recomendado para promoção.")
        if st.button("🚀 Promover para Produção", type="primary"):
            # Aqui entraria a chamada para mover o arquivo para produção / atualizar o registry
            st.balloons()
            st.success("Modelo promovido com sucesso! (Implementar lógica de arquivo)")
    else:
        st.error("❌ O novo modelo não supera o modelo atual. Manter o modelo em produção.")
        if st.button("Executar Validação Novamente"):
            st.rerun()