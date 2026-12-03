import streamlit as st
import pandas as pd
import numpy as np
import xgboost as xgb
from sklearn.model_selection import train_test_split
from sklearn.metrics import mean_absolute_error, mean_squared_error, r2_score
from src.data_loader import load_real_data
import warnings
warnings.filterwarnings('ignore')

def render():
    st.header("🔬 Laboratório de Treinamento e Validação")
    st.markdown("Ajuste os hiperparâmetros do modelo, altere o tamanho do teste e treine em tempo real para avaliar o desempenho.")
    
    df = load_real_data()
    if df.empty:
        return

    # Preparação básica dos dados
    df_model = df.copy()
    df_model['hour'] = df_model['datetime'].dt.hour
    df_model['day_of_week'] = df_model['datetime'].dt.dayofweek
    df_model['month'] = df_model['datetime'].dt.month
    df_model = pd.get_dummies(df_model, columns=['coffee_name', 'cash_type'], drop_first=True)
    
    target_col = 'money'
    # Remover colunas que não são features
    drop_cols = ['date', 'datetime', 'card', 'source_file']
    features = [c for c in df_model.columns if c not in drop_cols and c != target_col]
    
    X = df_model[features]
    y = df_model[target_col]

    # --- PAINEL DE CONTROLE LATERAL ---
    with st.sidebar:
        st.header("⚙️ Configurações do Modelo")
        test_size = st.slider("Tamanho do conjunto de Teste (%)", min_value=10, max_value=50, value=20, step=5) / 100
        
        st.subheader("Hiperparâmetros XGBoost")
        n_estimators = st.number_input("Nº de Árvores (n_estimators)", min_value=10, max_value=1000, value=100, step=10)
        max_depth = st.slider("Profundidade Máxima (max_depth)", min_value=2, max_value=15, value=5)
        learning_rate = st.number_input("Taxa de Aprendizado", min_value=0.01, max_value=1.0, value=0.1, step=0.01, format="%.2f")
        
        btn_treinar = st.button("🚀 Treinar Modelo com esses Parâmetros", type="primary")

    # --- TREINAMENTO E RESULTADOS ---
    if btn_treinar:
        with st.spinner("Dividindo dados e treinando o modelo..."):
            # Split
            X_train, X_test, y_train, y_test = train_test_split(X, y, test_size=test_size, random_state=42)
            
            # Modelo
            model = xgb.XGBRegressor(
                n_estimators=n_estimators, 
                max_depth=max_depth, 
                learning_rate=learning_rate, 
                random_state=42
            )
            model.fit(X_train, y_train)
            
            # Previsão
            y_pred = model.predict(X_test)
            
            # Métricas
            mae = mean_absolute_error(y_test, y_pred)
            rmse = np.sqrt(mean_squared_error(y_test, y_pred))
            r2 = r2_score(y_test, y_pred)
            
            # Salvar no session_state para exibir
            st.session_state['metricas_treino'] = {'mae': mae, 'rmse': rmse, 'r2': r2}
            st.session_state['dados_treino'] = {'len_train': len(X_train), 'len_test': len(X_test), 'features': len(features)}

    # Exibição
    if 'metricas_treino' in st.session_state:
        met = st.session_state['metricas_treino']
        dat = st.session_state['dados_treino']
        
        st.subheader("📊 Resultados do Treinamento")
        
        col1, col2, col3, col4 = st.columns(4)
        col1.metric("R² (Acurácia)", f"{met['r2']:.4f}")
        col2.metric("MAE (Erro Médio)", f"R$ {met['mae']:.2f}")
        col3.metric("RMSE", f"R$ {met['rmse']:.2f}")
        col4.metric("Amostras de Treino / Teste", f"{dat['len_train']} / {dat['len_test']}")
        
        st.info(f"O modelo foi treinado usando **{dat['features']} features** extraídas dos dados (hora, dia da semana, tipo de café, etc.).")
        
        st.divider()
        
        st.subheader("Promover Modelo para Produção?")
        st.markdown("Se as métricas acima forem melhores que o modelo atual em produção, você pode salvar este novo modelo.")
        
        if st.button("💾 Salvar Modelo com esses Parâmetros"):
            from src.model_trainer import save_model_with_metadata
            metadata = {
                "version": "2.0.0-lab",
                "algorithm": "XGBoost",
                "metrics": met,
                "params": {"n_estimators": n_estimators, "max_depth": max_depth, "learning_rate": learning_rate}
            }
            save_model_with_metadata(model, "xgboost", metadata)
            st.success("✅ Modelo salvo com sucesso na pasta registry!")
    else:
        st.info("👈 Use o painel lateral esquerdo para ajustar os parâmetros e clique em 'Treinar Modelo'.")