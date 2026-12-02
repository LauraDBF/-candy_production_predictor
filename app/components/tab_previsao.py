import streamlit as st
import pandas as pd
import plotly.graph_objects as go
import plotly.express as px

def render_tab_previsao(df_hist, df_pred, modelos_disponiveis, data_hoje):
    st.subheader("Previsão de Demanda Futura")
    
    modelo_selecionado = st.multiselect("Selecione os modelos para comparar:", modelos_disponiveis, default=modelos_disponiveis)
    if not modelo_selecionado:
        st.warning("Selecione pelo menos um modelo.")
        return

    df_futuro = df_pred[(df_pred['model_name'].isin(modelo_selecionado)) & (df_pred['ds'] > data_hoje)]
    if df_futuro.empty:
        st.info("Sem previsões futuras disponíveis.")
        return

    modelo_ref = modelo_selecionado[0]
    df_ref = df_futuro[df_futuro['model_name'] == modelo_ref]
    
    faturamento_total = df_ref['yhat'].sum()
    media_diaria = df_ref['yhat'].mean()
    dia_pico = df_ref.loc[df_ref['yhat'].idxmax()]
    
    col1, col2, col3 = st.columns(3)
    col1.metric("Faturamento Total Previsto (30d)", f"R$ {faturamento_total:,.2f}")
    col2.metric("Média Diária Prevista", f"R$ {media_diaria:,.2f}")
    col3.metric("Dia de Pico Previsto", f"{dia_pico['ds'].strftime('%d/%m/%Y')}", f"R$ {dia_pico['yhat']:,.2f}")

    media_historica = df_hist['y'].mean()
    variacao = ((media_diaria - media_historica) / media_historica) * 100
    
    if variacao > 5:
        st.markdown(f'<div class="insight-box"><b>📈 Insight de Negócio:</b> A tendência é de <b>crescimento de {variacao:.1f}%</b>. Reforce o estoque de grãos.</div>', unsafe_allow_html=True)
    elif variacao < -5:
        st.markdown(f'<div class="insight-box" style="background-color: #FADBD8; border-left-color: #C0392B;"><b>📉 Insight de Negócio:</b> Tendência de <b>queda de {abs(variacao):.1f}%</b>. Cuidado com excesso de compras.</div>', unsafe_allow_html=True)
    else:
        st.markdown(f'<div class="insight-box" style="background-color: #FCF3CF; border-left-color: #F1C40F;"><b>⚖️ Insight de Negócio:</b> Tendência de <b>estabilidade</b>. Mantenha o ritmo atual.</div>', unsafe_allow_html=True)

    st.markdown("#### Curva de Previsão vs Histórico")
    fig = go.Figure()
    df_hist_recente = df_hist.tail(60)
    fig.add_trace(go.Scatter(x=df_hist_recente['ds'], y=df_hist_recente['y'], mode='lines+markers', name='Histórico Recente', line=dict(color='#7F8C8D', width=2)))
    
    colors = ['#2980B9', '#D35400']
    for i, model in enumerate(modelo_selecionado):
        df_model = df_pred[df_pred['model_name'] == model]
        fig.add_trace(go.Scatter(x=df_model['ds'], y=df_model['yhat'], mode='lines', name=f'Prev. {model.upper()}', line=dict(color=colors[i%2], width=3)))
    
    fig.add_vline(x=data_hoje, line_dash="dash", line_color="#E74C3C", annotation_text="Hoje", annotation_position="top right")
    fig.update_layout(plot_bgcolor='#FFFFFF', hovermode="x unified", margin=dict(l=0, r=0, t=30, b=0))
    st.plotly_chart(fig, use_container_width=True)

    col_g1, col_g2 = st.columns(2)
    with col_g1:
        st.markdown("#### Previsão por Dia da Semana")
        df_ref_dias = df_ref.copy()
        df_ref_dias['dia_semana'] = df_ref_dias['ds'].dt.day_name()
        dias_pt = {'Monday': 'Seg', 'Tuesday': 'Ter', 'Wednesday': 'Qua', 'Thursday': 'Qui', 'Friday': 'Sex', 'Saturday': 'Sáb', 'Sunday': 'Dom'}
        df_ref_dias['dia_semana'] = df_ref_dias['dia_semana'].map(dias_pt)
        
        vendas_dia = df_ref_dias.groupby('dia_semana')['yhat'].mean().reset_index()
        ordem_dias = ['Seg', 'Ter', 'Qua', 'Qui', 'Sex', 'Sáb', 'Dom']
        vendas_dia['dia_semana'] = pd.Categorical(vendas_dia['dia_semana'], categories=ordem_dias, ordered=True)
        vendas_dia = vendas_dia.sort_values('dia_semana')
        
        fig_dias = px.bar(vendas_dia, x='dia_semana', y='yhat', color='yhat', color_continuous_scale='Blues', labels={'yhat': 'Média Prevista (R$)', 'dia_semana': 'Dia'})
        fig_dias.update_layout(plot_bgcolor='#FFFFFF', showlegend=False, coloraxis_showscale=False, margin=dict(l=0, r=0, t=10, b=0))
        st.plotly_chart(fig_dias, use_container_width=True)

    with col_g2:
        st.markdown("#### Detalhamento da Previsão (Tabela)")
        tabela = df_ref[['ds', 'yhat', 'yhat_lower', 'yhat_upper']].copy()
        tabela.columns = ['Data', 'Previsão Central (R$)', 'Cenário Pessimista (R$)', 'Cenário Otimista (R$)']
        tabela['Data'] = tabela['Data'].dt.strftime('%d/%m/%Y')
        for col in tabela.columns[1:]:
            tabela[col] = tabela[col].apply(lambda x: f"R$ {x:,.2f}")
            
        st.dataframe(tabela.head(10), use_container_width=True, hide_index=True)