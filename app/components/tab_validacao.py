import streamlit as st
import pandas as pd
import plotly.graph_objects as go
from src.database import read_dataframe

def render_tab_validacao():
    st.subheader("Avaliação de Performance dos Modelos")
    st.markdown("Os modelos foram testados com dados que **não viram** durante o treinamento (Holdout de 20%) para simular o mundo real.")
    
    df_metrics = read_dataframe('model_metrics')
    df_pred = read_dataframe('predictions')
    modelos_disponiveis = df_pred['model_name'].unique().tolist() if not df_pred.empty else []

    if not df_metrics.empty:
        col1, col2 = st.columns(2)
        with col1:
            st.dataframe(df_metrics.style.format({'mae': 'R$ {:.2f}', 'mape': '{:.1f}%'}), use_container_width=True)
        with col2:
            st.info("O MAPE (Erro Percentual) indica o quanto o modelo erra. Abaixo de 15% é excelente para varejo. MAE é o erro em Reais.")
    
    st.markdown("---")
    if modelos_disponiveis:
        model_val = st.selectbox("Selecione o modelo para visualizar o Backtesting:", modelos_disponiveis)
        df_val = read_dataframe(f'validation_{model_val}')
        
        if not df_val.empty:
            df_val['ds'] = pd.to_datetime(df_val['ds'])
            fig_val = go.Figure()
            fig_val.add_trace(go.Scatter(x=df_val['ds'], y=df_val['y_real'], mode='lines+markers', name='Venda Real', line=dict(color='#2E8B57')))
            fig_val.add_trace(go.Scatter(x=df_val['ds'], y=df_val['y_pred'], mode='lines', name='Previsão do Modelo', line=dict(color='#FF6347', dash='dash')))
            fig_val.update_layout(title="Teste Cego: Dados reais que o modelo tentou prever", plot_bgcolor='#FFFFFF')
            st.plotly_chart(fig_val, use_container_width=True)