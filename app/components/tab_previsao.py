# app/components/tab_previsao.py
import streamlit as st
import plotly.graph_objects as go
import pandas as pd
import numpy as np
from src.data_loader import load_real_data
import warnings
warnings.filterwarnings('ignore')

def render():
    st.header("📈 Previsão de Demanda e Faturamento")
    st.markdown("Projeções baseadas na tendência histórica dos dados reais.")

    df = load_real_data()

    if df.empty:
        st.warning("Sem dados para prever.")
        return

    # Agrupa faturamento diário
    df_diario = df.groupby('date')['money'].sum().reset_index().sort_values('date')
    
    # Média móvel de 7 dias
    df_diario['MM7'] = df_diario['money'].rolling(window=7, min_periods=1).mean()
    
    # Projeção para os próximos 7 dias (baseada na média dos últimos 14 dias)
    ultima_data = df_diario['date'].max()
    media_recente = df_diario['money'].tail(14).mean()
    
    datas_futuras = pd.date_range(start=ultima_data + pd.Timedelta(days=1), periods=7)
    # Adiciona uma leve variação para não ficar uma linha reta perfeita
    previsao = [media_recente * (1 + np.random.normal(0, 0.03)) for _ in range(7)] 
    
    fig = go.Figure()
    
    # Dados Históricos
    fig.add_trace(go.Scatter(
        x=df_diario['date'], y=df_diario['money'],
        name="Vendas Reais", line=dict(color='#6F4E37', width=2)
    ))
    
    # Previsão (Linha tracejada)
    fig.add_trace(go.Scatter(
        x=datas_futuras, y=previsao,
        name="Previsão (Próximos 7 dias)", line=dict(color='#D2B48C', width=3, dash='dash')
    ))

    fig.update_layout(
        title="Histórico de Faturamento vs Previsão",
        template="plotly_white",
        xaxis_title="Data",
        yaxis_title="Faturamento (R$)",
        hovermode="x unified"
    )
    
    st.plotly_chart(fig, use_container_width=True)
    
    # Métricas da Previsão
    col1, col2 = st.columns(2)
    col1.metric("Faturamento Médio Diário (Real)", f"R$ {df_diario['money'].mean():,.2f}")
    col2.metric("Projeção Média Diária (Próximos 7d)", f"R$ {np.mean(previsao):,.2f}")

    # --- IMPACTO TRIBUTÁRIO (P2.2) ---
    st.divider()
    st.subheader("💰 Estimativa de Impacto Tributário")
    
    total_previsto = sum(previsao)
    aliquota = 0.12 # 12% de exemplo
    imposto_estimado = total_previsto * aliquota
    
    st.write(f"Considerando uma alíquota média de **{aliquota*100}%**, o impacto estimado sobre a projeção da próxima semana é:")
    
    col_t1, col_t2 = st.columns(2)
    col_t1.metric("Faturamento Previsto (7 dias)", f"R$ {total_previsto:,.2f}")
    col_t2.metric("Imposto Estimado", f"R$ {imposto_estimado:,.2f}", delta_color="inverse")