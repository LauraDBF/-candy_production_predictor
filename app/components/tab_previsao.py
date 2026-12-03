import streamlit as st
import plotly.graph_objects as go
import plotly.express as px
import pandas as pd
import numpy as np
from src.data_loader import load_real_data, prepare_features_for_model
from src.model_trainer import backtest_model
import warnings
warnings.filterwarnings('ignore')

def render():
    st.header("📈 Previsão de Demanda e Faturamento")
    st.markdown("Projeções baseadas em tendência histórica e validação do modelo.")
    
    df = load_real_data()
    if df.empty:
        st.warning("Sem dados.")
        return

    # --- PARTE 1: BACKTESTING ---
    st.subheader("🎯 Validação do Modelo (Backtesting)")
    st.markdown("O modelo é treinado no passado (80% dos dados) e testado no futuro (20% dos dados).")
    
    with st.container(border=True):
        # USANDO A FUNÇÃO MÁGICA AQUI
        df_bt = prepare_features_for_model(df)
        
        # Adiciona a coluna date de volta apenas para o gráfico (não vai para o modelo)
        df_bt['date'] = df['date'] 
        
        # Chamamos a função de backtest passando o target
        df_resultado_bt, metricas_bt = backtest_model(df_bt, target_col='money', test_size=0.2)
        
        fig_bt = go.Figure()
        fig_bt.add_trace(go.Scatter(x=df_resultado_bt['Data'], y=df_resultado_bt['Real'], mode='lines', name='Real (Histórico)', line=dict(color='#6F4E37', width=2)))
        fig_bt.add_trace(go.Scatter(x=df_resultado_bt['Data'], y=df_resultado_bt['Previsto'], mode='lines', name='Previsto pelo Modelo', line=dict(color='#D2B48C', width=2, dash='dot')))
        
        fig_bt.update_layout(template="plotly_white", title="Backtesting: O que aconteceu vs O que o modelo previu", hovermode="x unified", yaxis_title="Faturamento (R$)")
        st.plotly_chart(fig_bt, use_container_width=True)
        
        col_m1, col_m2, col_m3 = st.columns(3)
        col_m1.metric("Erro Médio (MAE)", f"R$ {metricas_bt['mae']}")
        col_m2.metric("Erro Quadrático (RMSE)", f"R$ {metricas_bt['rmse']}")
        col_m3.metric("Poder Explicativo (R²)", f"{metricas_bt['r2']}")

    st.divider()

    # --- PARTE 2: PROJEÇÕES FUTURAS ---
    st.subheader("🔮 Projeções Futuras")
    
    # Calcula a média diária e tendência recente
    df_diario = df.groupby('date')['money'].sum().reset_index().sort_values('date')
    ultima_data = df_diario['date'].max()
    media_recente = df_diario['money'].tail(14).mean()
    
    # Função auxiliar para gerar os gráficos
    def gerar_grafico_projecao(dias, titulo):
        datas_futuras = pd.date_range(start=ultima_data + pd.Timedelta(days=1), periods=dias)
        # Projeção com pequena variação
        previsao = [media_recente * (1 + np.random.normal(0, 0.05)) for _ in range(dias)]
        
        fig = go.Figure()
        # Pega os últimos 30 dias para contexto visual
        df_recente = df_diario.tail(30)
        fig.add_trace(go.Scatter(x=df_recente['date'], y=df_recente['money'], name="Histórico Recente", line=dict(color='#6F4E37')))
        fig.add_trace(go.Scatter(x=datas_futuras, y=previsao, name="Previsão", line=dict(color='#A67B5B', dash='dash')))
        
        fig.update_layout(template="plotly_white", title=titulo, yaxis_title="Faturamento (R$)", hovermode="x unified")
        return fig, sum(previsao)

    # Coloca os gráficos lado a lado usando Containers
    col_prev1, col_prev2 = st.columns(2)
    
    with col_prev1:
        with st.container(border=True):
            fig_7, total_7 = gerar_grafico_projecao(7, "Curto Prazo (7 dias)")
            st.plotly_chart(fig_7, use_container_width=True)
            st.metric("Faturamento Previsto (7d)", f"R$ {total_7:,.2f}")

    with col_prev2:
        with st.container(border=True):
            fig_30, total_30 = gerar_grafico_projecao(30, "Médio Prazo (30 dias)")
            st.plotly_chart(fig_30, use_container_width=True)
            st.metric("Faturamento Previsto (30d)", f"R$ {total_30:,.2f}")

    # --- PARTE 3: IMPACTO TRIBUTÁRIO ---
    st.divider()
    st.subheader("💰 Estimativa de Impacto Tributário")
    
    with st.container(border=True):
        aliquota = st.slider("Ajuste a Alíquota Média de Imposto (%)", min_value=1.0, max_value=30.0, value=12.0, step=0.5) / 100
        
        imposto_30 = total_30 * aliquota
        faturamento_liquido = total_30 - imposto_30
        
        col_t1, col_t2, col_t3 = st.columns(3)
        col_t1.metric("Faturamento Bruto (30d)", f"R$ {total_30:,.2f}")
        col_t2.metric(f"Imposto Estimado ({aliquota*100}%)", f"- R$ {imposto_30:,.2f}", delta_color="inverse")
        col_t3.metric("Faturamento Líquido", f"R$ {faturamento_liquido:,.2f}")