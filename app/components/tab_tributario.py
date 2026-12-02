import streamlit as st

def render_tab_tributario(df_pred, modelos_disponiveis, data_hoje):
    st.subheader("Simulador de Impacto Tributário")
    aliquota = st.slider("Alíquota de Imposto (%)", 0.0, 30.0, 10.0)
    fat_prev = df_pred[(df_pred['model_name'] == modelos_disponiveis[0]) & (df_pred['ds'] > data_hoje)]['yhat'].sum()
    imposto = fat_prev * (aliquota / 100)
    lucro = fat_prev - imposto
    
    st.markdown("---")
    col_t1, col_t2, col_t3 = st.columns(3)
    col_t1.metric("Faturamento Previsto", f"R$ {fat_prev:,.2f}")
    col_t2.metric(f"Imposto ({aliquota}%)", f"R$ {imposto:,.2f}")
    col_t3.metric("Margem Líquida", f"R$ {lucro:,.2f}")