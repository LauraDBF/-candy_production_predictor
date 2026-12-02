import streamlit as st

def render_tab_estoque(df_pred, modelos_disponiveis, data_hoje):
    st.subheader("Inteligência de Reposição de Estoque")
    col1, col2 = st.columns(2)
    with col1:
        ticket = st.number_input("Ticket Médio (R$)", value=30.0)
        gramas = st.number_input("Café por bebida (g)", value=18.0)
    with col2:
        estoque_atual = st.number_input("Estoque Atual (kg)", value=5.0)
        lead_time = st.number_input("Lead Time do Fornecedor (dias)", value=3)
    
    prox_dias = df_pred[(df_pred['model_name'] == modelos_disponiveis[0]) & (df_pred['ds'] > data_hoje)].head(7)
    demanda_semana = prox_dias['yhat'].sum() / ticket
    graos_necessarios = (demanda_semana * gramas) / 1000
    
    st.markdown("---")
    col_m1, col_m2, col_m3 = st.columns(3)
    col_m1.metric("Necessidade 7 dias", f"{graos_necessarios:.2f} kg")
    col_m2.metric("Estoque Atual", f"{estoque_atual:.2f} kg")
    col_m3.metric("Cobertura de Estoque", f"{(estoque_atual/graos_necessarios)*7:.1f} dias")
    
    if (estoque_atual/graos_necessarios)*7 <= lead_time:
        st.error(f"🚨 **AÇÃO NECESSÁRIA:** Seu estoque acaba em menos de {lead_time} dias. Faça um pedido hoje!")
    else:
        st.success("✅ Estoque saudável para os próximos dias.")