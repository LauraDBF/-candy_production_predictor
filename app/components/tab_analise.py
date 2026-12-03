# app/components/tab_analise.py
import streamlit as st
import plotly.express as px
import plotly.graph_objects as go
import pandas as pd
from src.data_loader import load_real_data

def render():
    st.header("🔬 Análise Profunda de Comportamento")
    st.markdown("Insights extraídos dos dados para tomada de decisão rápida.")
    
    df = load_real_data()
    if df.empty:
        st.warning("Sem dados.")
        return

    # Criar coluna de Mês para análise
    df['month_year'] = df['date'].dt.strftime('%Y-%m')

    # --- BLOCO 1: DIAS DA SEMANA E HORÁRIOS ---
    st.subheader("Quando a cafeteria vende mais?")
    col1, col2 = st.columns(2)
    
    with col1:
        # Vendas por dia da semana
        ordem_dias = ['Monday', 'Tuesday', 'Wednesday', 'Thursday', 'Friday', 'Saturday', 'Sunday']
        dias_pt = ['Seg', 'Ter', 'Qua', 'Qui', 'Sex', 'Sáb', 'Dom']
        
        vendas_dia = df.groupby('day_of_week')['money'].sum().reindex(ordem_dias).reset_index()
        vendas_dia['dia_pt'] = dias_pt
        
        fig_dias = px.bar(
            vendas_dia, x='dia_pt', y='money', 
            title="Faturamento por Dia da Semana",
            template="plotly_white", color_discrete_sequence=["#6F4E37"]
        )
        st.plotly_chart(fig_dias, use_container_width=True)
        
        dia_top = vendas_dia.loc[vendas_dia['money'].idxmax()]
        st.success(f"💡 **Insight:** O melhor dia é **{dia_top['dia_pt']}** com faturamento de R$ {dia_top['money']:,.2f}.")

    with col2:
        # Heatmap de Horário vs Dia da Semana
        df['day_of_week_pt'] = df['day_of_week'].map(dict(zip(ordem_dias, dias_pt)))
        
        pivot = df.pivot_table(index='day_of_week_pt', columns='hour', values='money', aggfunc='count').reindex(dias_pt)
        
        fig_heat = px.imshow(
            pivot, 
            labels=dict(x="Hora do Dia", y="Dia da Semana", color="Transações"),
            title="Mapa de Calor: Transações por Hora/Dia",
            template="plotly_white",
            color_continuous_scale="Oranges" # Escala condizente com café
        )
        st.plotly_chart(fig_heat, use_container_width=True)

    st.divider()

    # --- BLOCO 2: EVOLUÇÃO DO TOP 5 AO LONGO DOS MESES ---
    st.subheader("Os cafés mais amados mudam com o tempo?")
    
    # Pega o Top 5 geral
    top5_geral = df['coffee_name'].value_counts().head(5).index.tolist()
    
    # Filtra apenas o top 5 e agrupa por mês
    df_top5 = df[df['coffee_name'].isin(top5_geral)]
    evolucao_top5 = df_top5.groupby(['month_year', 'coffee_name']).size().reset_index(name='quantidade')
    
    fig_evolucao = px.line(
        evolucao_top5, 
        x='month_year', 
        y='quantidade', 
        color='coffee_name',
        markers=True,
        title="Evolução de Vendas do Top 5 Cafés (Mensal)",
        template="plotly_white"
    )
    st.plotly_chart(fig_evolucao, use_container_width=True)
    
    st.info("💡 **Insight:** Observe se há quedas bruscas. Se um café sumir do gráfico em um mês, pode indicar falta de estoque ou sazonalidade.")

    st.divider()

    # --- BLOCO 3: O HORÁRIO DE PICO MUDA POR MÊS? ---
    st.subheader("Análise de Horário de Pico Mês a Mês")
    
    # Encontra a hora com mais vendas em cada mês
    pico_por_mes = df.groupby(['month_year', 'hour']).size().reset_index(name='vendas')
    idx = pico_por_mes.groupby('month_year')['vendas'].idxmax()
    pico_max = pico_por_mes.loc[idx]
    
    fig_pico = px.bar(
        pico_max, 
        x='month_year', 
        y='hour', 
        text='hour',
        title="Hora de Maior Movimento por Mês",
        template="plotly_white",
        color_discrete_sequence=["#A67B5B"]
    )
    fig_pico.update_traces(texttemplate='%{text}h', textposition='outside')
    fig_pico.update_yaxes(dtick=1)
    st.plotly_chart(fig_pico, use_container_width=True)