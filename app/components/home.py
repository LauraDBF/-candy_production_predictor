# app/components/home.py
import streamlit as st
import plotly.express as px
import pandas as pd
from src.data_loader import load_real_data

def render():
    st.title("☕ Auredo Coffee — Visão Geral")
    st.markdown("Análise exploratória e monitoramento de vendas baseados nos dados reais.")
    st.divider()

    df = load_real_data()

    if df.empty:
        st.warning("Sem dados para exibir. Verifique o arquivo index_1.csv.")
        return

    # --- FILTRO DE PERÍODO (P2.1) ---
    min_date = df['date'].min().date()
    max_date = df['date'].max().date()
    
    col_data1, col_data2 = st.columns(2)
    start_date = col_data1.date_input("Data de Início", min_date, min_value=min_date, max_value=max_date)
    end_date = col_data2.date_input("Data de Fim", max_date, min_value=min_date, max_value=max_date)
    
    # Filtra o dataframe
    mask = (df['date'].dt.date >= start_date) & (df['date'].dt.date <= end_date)
    df_filtered = df.loc[mask]

    if df_filtered.empty:
        st.warning("Nenhum dado encontrado para este período.")
        return

    # --- KPIs REAIS (Filtrados) ---
    total_vendas = df_filtered['money'].sum()
    ticket_medio = df_filtered['money'].mean()
    total_transacoes = len(df_filtered)

    col1, col2, col3 = st.columns(3)
    col1.metric("Faturamento no Período", f"R$ {total_vendas:,.2f}")
    col2.metric("Ticket Médio", f"R$ {ticket_medio:,.2f}")
    col3.metric("Transações", f"{total_transacoes:,}")

    st.divider()

    # --- GRÁFICO 1: Faturamento Diário ---
    st.subheader("Evolução do Faturamento Diário")
    df_diario = df_filtered.groupby('date')['money'].sum().reset_index()
    
    fig_line = px.area(
        df_diario, x='date', y='money',
        template="plotly_white",
        color_discrete_sequence=["#6F4E37"] # Marrom Café
    )
    st.plotly_chart(fig_line, use_container_width=True)

    # --- GRÁFICO 2 e 3 ---
    col_graf1, col_graf2 = st.columns(2)
    
    with col_graf1:
        st.subheader("Top 5 Cafés Mais Vendidos")
        top_cafes = df_filtered['coffee_name'].value_counts().head(5).reset_index()
        top_cafes.columns = ['coffee_name', 'quantidade']
        
        fig_bar = px.bar(
            top_cafes, x='quantidade', y='coffee_name', orientation='h',
            template="plotly_white", 
            color_discrete_sequence=["#A67B5B"]
        )
        fig_bar.update_layout(yaxis={'categoryorder':'total ascending'})
        st.plotly_chart(fig_bar, use_container_width=True)

    with col_graf2:
        st.subheader("Horário de Pico (Transações)")
        vendas_hora = df_filtered.groupby('hour')['money'].count().reset_index()
        vendas_hora.columns = ['hour', 'transacoes']
        
        fig_hour = px.bar(
            vendas_hora, x='hour', y='transacoes',
            template="plotly_white", 
            color_discrete_sequence=["#D2B48C"]
        )
        st.plotly_chart(fig_hour, use_container_width=True)

    # --- PREFERÊNCIA DE PAGAMENTO (CORRIGIDO) ---
    st.subheader("Preferência de Pagamento")
    pagamento_counts = df_filtered['payment_method'].value_counts().reset_index()
    pagamento_counts.columns = ['Metodo', 'Quantidade']
    
    # Forçando as cores da identidade visual (Marrom e Bege)
    fig_pie = px.pie(
        pagamento_counts, 
        names='Metodo', 
        values='Quantidade', 
        hole=0.4, 
        template="plotly_white",
        color='Metodo',
        color_discrete_map={'Card': '#6F4E37', 'Cash': '#D2B48C'} # Corrige o azul/vermelho
    )
    st.plotly_chart(fig_pie, use_container_width=True)