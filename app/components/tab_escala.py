import streamlit as st
import plotly.express as px
from src.database import read_dataframe

def render_tab_escala():
    st.subheader("Otimização de Escala (Regra 5x2)")
    baristas = st.slider("Baristas disponíveis na semana", 1, 10, 4)
    
    st.markdown("#### Análise de Horários de Pico (Histórico)")
    df_horarios = read_dataframe('hourly_sales')
    if not df_horarios.empty:
        fig_h = px.line(df_horarios, x='hour', y='total_money', color='coffee_name', title="Vendas por Hora do Dia", markers=True)
        fig_h.update_layout(plot_bgcolor='#FFFFFF')
        st.plotly_chart(fig_h, use_container_width=True)
        st.info("💡 **Decisão:** Aloque mais baristas entre as 10h e 14h, que é o pico de vendas.")
    else:
        st.warning("Dados de horários não encontrados. Rode `python -m src.customer_analysis`.")