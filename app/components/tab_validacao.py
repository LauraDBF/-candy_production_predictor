import streamlit as st
import pandas as pd
import plotly.graph_objects as go
import plotly.express as px
from src.data_loader import load_real_data, prepare_features_for_model
from src.model_trainer import train_and_compare_models

def render():
    st.header("🧪 Validação e Laboratório de Modelos")
    st.markdown("Treine, compare e selecione o melhor modelo para a cafeteria diretamente pela interface.")
    
    df = load_real_data()
    if df.empty:
        st.warning("Sem dados.")
        return

    # Prepara as features
    df_features = prepare_features_for_model(df)
    
    st.divider()

    # --- CONFIGURAÇÃO DOS MODELOS ---
    st.subheader("⚙️ Configuração dos Modelos")
    
    col_m1, col_m2, col_m3 = st.columns(3)
    
    with col_m1:
        st.markdown("**XGBoost & Random Forest**")
        use_xgb = st.checkbox("Incluir XGBoost", value=True)
        if use_xgb:
            xgb_n_estimators = st.slider("Nº Estimadores (XGB)", 50, 300, 100, 50)
            xgb_max_depth = st.slider("Profundidade Máx (XGB)", 3, 10, 5, 1)
            
        use_rf = st.checkbox("Incluir Random Forest", value=False)
            
    with col_m2:
        st.markdown("**Gradient Boosting**")
        use_gb = st.checkbox("Incluir Gradient Boosting", value=True)
        if use_gb:
            gb_n_estimators = st.slider("Nº Estimadores (GB)", 50, 300, 100, 50)
            gb_learning_rate = st.slider("Learning Rate (GB)", 0.01, 0.3, 0.1, 0.01)
            gb_max_depth = st.slider("Profundidade Máx (GB)", 3, 10, 3, 1)

    with col_m3:
        st.markdown("**Prophet (Séries Temporais)**")
        use_prophet = st.checkbox("Incluir Prophet", value=True)
        if use_prophet:
            prophet_seasonality = st.selectbox("Modo de Sazonalidade", ["multiplicative", "additive"], index=0)
            st.caption("Multiplicativo é ideal para vendas que crescem proporcionalmente.")

    st.markdown("---")
    
    # Modelos mais simples (Regressão Linear)
    col_extra1, col_extra2 = st.columns(2)
    with col_extra1:
        st.markdown("**Regressão Linear**")
        use_lr = st.checkbox("Incluir Regressão Linear", value=False)

    # Botão para rodar
    if st.button("🚀 Treinar e Comparar Modelos", type="primary", width='stretch'):
        with st.spinner("Treinando modelos... Isso pode levar alguns segundos (especialmente o Prophet)."):
            
            models_config = {}
            if use_xgb:
                models_config['XGBoost'] = {'n_estimators': xgb_n_estimators, 'max_depth': xgb_max_depth, 'random_state': 42}
            if use_gb:
                models_config['Gradient Boosting'] = {'n_estimators': gb_n_estimators, 'learning_rate': gb_learning_rate, 'max_depth': gb_max_depth, 'random_state': 42}
            if use_rf:
                models_config['Random Forest'] = {'n_estimators': 100, 'max_depth': 10, 'random_state': 42}
            if use_lr:
                models_config['Regressão Linear'] = {}
            if use_prophet:
                models_config['Prophet'] = {'seasonality_mode': prophet_seasonality, 'weekly_seasonality': True, 'yearly_seasonality': False}
                
            if not models_config:
                st.warning("Selecione pelo menos um modelo para treinar.")
            else:
                results, trained_models = train_and_compare_models(df_features, target_col='money', models_config=models_config)
                
                st.session_state['results_comparacao'] = results
                st.session_state['trained_models'] = trained_models
                
                st.success("Treinamento concluído com sucesso!")

    st.divider()

    # --- RESULTADOS DA COMPARAÇÃO ---
    if 'results_comparacao' in st.session_state:
        st.subheader("🏆 Ranking de Modelos")
        results = st.session_state['results_comparacao']
        
        df_results = pd.DataFrame(results).T
        df_results = df_results.reset_index().rename(columns={'index': 'Modelo'})
        
        # Tratamento de erro caso algum modelo tenha falhado
        if 'Erro' in df_results.columns:
            df_erros = df_results[df_results['Erro'].notna()]
            if not df_erros.empty:
                st.error("Alguns modelos falharam no treinamento:")
                for _, row in df_erros.iterrows():
                    st.write(f"- **{row['Modelo']}**: {row['Erro']}")
                # Remove os que falharam para o ranking
                df_results = df_results[df_results['Erro'].isna()].drop(columns=['Erro'])
        
        if not df_results.empty:
            # Ordena pelo R² (maior é melhor)
            if 'R²' in df_results.columns:
                df_results = df_results.sort_values('R²', ascending=False)
            
            with st.container(border=True):
                st.dataframe(
                    df_results.style.highlight_max(subset=['R²'], color='lightgreen')
                                   .highlight_min(subset=['MAE', 'RMSE'], color='lightgreen'),
                    width='stretch',
                    hide_index=True
                )
                
                melhor_modelo = df_results.iloc[0]['Modelo']
                melhor_r2 = df_results.iloc[0]['R²']
                st.success(f"💡 **Insight:** O modelo **{melhor_modelo}** obteve o melhor desempenho com R² de **{melhor_r2}**.")

            st.markdown("#### Visualização Comparativa")
            
            # Gráfico de barras comparando os modelos
            fig_comp = px.bar(
                df_results, 
                x='Modelo', 
                y='R²', 
                text='R²',
                title="Poder Explicativo (R²) por Modelo",
                template="plotly_white",
                color='Modelo',
                color_discrete_sequence=px.colors.qualitative.Pastel
            )
            fig_comp.update_traces(texttemplate='%{text:.4f}', textposition='outside')
            st.plotly_chart(fig_comp, width='stretch')