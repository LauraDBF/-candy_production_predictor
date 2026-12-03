# src/model_trainer.py
import os
import joblib
import json
import pandas as pd
import numpy as np
from datetime import datetime
import xgboost as xgb
from sklearn.metrics import mean_absolute_error, mean_squared_error, r2_score
from sklearn.model_selection import train_test_split

# Caminho absoluto para evitar problemas de diretório no Streamlit ou Jupyter
BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
MODELS_DIR = os.path.join(BASE_DIR, "models", "registry")

def save_model_with_metadata(model, model_name: str, metadata: dict):
    """Salva o modelo e seus metadados (P0.2)"""
    if not os.path.exists(MODELS_DIR):
        os.makedirs(MODELS_DIR)
    
    version = f"v{metadata.get('version', '1.0.0')}"
    date_str = datetime.now().strftime("%Y-%m-%d")
    filename = f"{model_name}_{version}_{date_str}.pkl"
    filepath = os.path.join(MODELS_DIR, filename)
    
    # Salva o modelo
    joblib.dump(model, filepath)
    
    # Salva os metadados
    metadata['filename'] = filename
    metadata['saved_at'] = date_str
    meta_path = os.path.join(MODELS_DIR, f"{model_name}_{version}.json")
    
    with open(meta_path, 'w', encoding='utf-8') as f:
        json.dump(metadata, f, indent=4, ensure_ascii=False)
        
    print(f"✅ Modelo salvo com sucesso em: {filepath}")
    print(f"✅ Metadados salvos em: {meta_path}")

def load_model_safely(model_name: str, expected_features: list):
    """
    Carrega o modelo validando se ele está de acordo com o esperado (P0.1 / P0.2).
    Lança exceção clara se houver incompatibilidade, evitando crash silencioso.
    """
    if not os.path.exists(MODELS_DIR):
        os.makedirs(MODELS_DIR)
        
    files = [f for f in os.listdir(MODELS_DIR) if f.startswith(model_name) and f.endswith('.pkl')]
    
    if not files:
        raise FileNotFoundError(f"Nenhum modelo .pkl encontrado na pasta {MODELS_DIR} para '{model_name}'.")
    
    latest_file = sorted(files)[-1] # Pega o mais recente
    filepath = os.path.join(MODELS_DIR, latest_file)
    
    try:
        model = joblib.load(filepath)
    except Exception as e:
        raise RuntimeError(f"Falha ao carregar o modelo {latest_file}. Verifique as versões das libs. Erro: {e}")
    
    # Validação de Schema (Proteção contra quebra)
    if hasattr(model, 'feature_names_in_'):
        model_features = list(model.feature_names_in_)
        missing = [f for f in expected_features if f not in model_features]
        if missing:
            raise ValueError(f"Schema incompatível. Features faltando no modelo: {missing}")
            
    return model

def train_xgboost(df: pd.DataFrame, target_col: str = 'sales', test_size: float = 0.2):
    """
    Treina um modelo XGBoost de regressão.
    Assume que o dataframe já passou pelo build_features.
    """
    print("Iniciando treinamento do XGBoost...")
    
    # Remove colunas não preditivas (como datas brutas ou IDs)
    # Ajuste essa lista conforme as colunas reais do seu DataFrame
    drop_cols = [target_col, 'date', 'timestamp', 'card_id', 'transaction_id']
    features = [c for c in df.columns if c not in drop_cols]
    
    X = df[features]
    y = df[target_col]
    
    # Split Treino/Teste
    X_train, X_test, y_train, y_test = train_test_split(X, y, test_size=test_size, random_state=42)
    
    # Treino do modelo
    model = xgb.XGBRegressor(
        n_estimators=100,
        learning_rate=0.1,
        max_depth=5,
        random_state=42,
        objective='reg:squarederror',
        enable_categorical=False # Força o XGBoost a exigir apenas números
    )
    
    model.fit(X_train, y_train)
    
    # Avaliação
    preds = model.predict(X_test)
    mae = mean_absolute_error(y_test, preds)
    rmse = np.sqrt(mean_squared_error(y_test, preds))
    r2 = r2_score(y_test, preds)
    
    metrics = {
        "mae": round(mae, 4),
        "rmse": round(rmse, 4),
        "r2": round(r2, 4)
    }
    
    print(f"Treinamento concluído! Métricas: {metrics}")
    return model, metrics, features

def predict_stock(demand_forecast: float, lead_time_days: int, safety_stock: float) -> dict:
    """P1.8 e P1.9 - Cálculo de ponto de pedido e estoque de segurança"""
    reorder_point = (demand_forecast * lead_time_days) + safety_stock
    
    return {
        "reorder_point": reorder_point,
        "demand_forecast": demand_forecast,
        "safety_stock": safety_stock,
        "alert": demand_forecast < reorder_point
    }