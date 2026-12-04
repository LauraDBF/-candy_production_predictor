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
from sklearn.ensemble import RandomForestRegressor
from sklearn.linear_model import LinearRegression
from sklearn.metrics import mean_absolute_error, mean_squared_error, r2_score
from sklearn.ensemble import GradientBoostingRegressor
from prophet import Prophet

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
    drop_cols = [target_col, 'date', 'timestamp', 'card_id', 'transaction_id', 'datetime']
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

def backtest_model(df_features: pd.DataFrame, target_col: str = 'money', test_size: float = 0.2):
    """
    Treina o modelo em uma parte dos dados e prevê no resto para validar a acurácia histórica.
    Retorna as datas, os valores reais e os valores previstos para montar o gráfico no Streamlit.
    """
    import pandas as pd
    import numpy as np
    import xgboost as xgb
    from sklearn.metrics import mean_absolute_error, mean_squared_error, r2_score
    from sklearn.model_selection import train_test_split

    df_model = df_features.copy()
    
    # Tenta manter a data para o eixo X do gráfico, mas remove do treino do modelo
    if 'date' in df_model.columns:
        datas = df_model['date']
    else:
        datas = pd.Series(range(len(df_model)))

    # Remove colunas que não são features (mas garante que 'date' não vá para o X)
    drop_cols = [target_col, 'date', 'datetime', 'card', 'source_file']
    features = [c for c in df_model.columns if c not in drop_cols]
    
    X = df_model[features]
    y = df_model[target_col]

    # Split (shuffle=False crucial para séries temporais, mantém a ordem cronológica)
    X_train, X_test, y_train, y_test, datas_train, datas_test = train_test_split(
        X, y, datas, test_size=test_size, shuffle=False 
    )

    # Treina modelo rápido (usando os mesmos parâmetros do treino principal)
    model = xgb.XGBRegressor(n_estimators=100, learning_rate=0.1, max_depth=5, random_state=42)
    model.fit(X_train, y_train)

    # Prevê
    preds = model.predict(X_test)

    # Calcula métricas
    mae = mean_absolute_error(y_test, preds)
    rmse = np.sqrt(mean_squared_error(y_test, preds))
    r2 = r2_score(y_test, preds)

    # Retorna um DataFrame com o resultado para facilitar o Plotly
    df_resultado = pd.DataFrame({
        'Data': datas_test,
        'Real': y_test,
        'Previsto': preds
    }).sort_values('Data')

    metricas = {
        'mae': round(mae, 2), 
        'rmse': round(rmse, 2), 
        'r2': round(r2, 4)
    }

    return df_resultado, metricas

def predict_stock(demand_forecast: float, lead_time_days: int, safety_stock: float) -> dict:
    """P1.8 e P1.9 - Cálculo de ponto de pedido e estoque de segurança"""
    reorder_point = (demand_forecast * lead_time_days) + safety_stock
    
    return {
        "reorder_point": reorder_point,
        "demand_forecast": demand_forecast,
        "safety_stock": safety_stock,
        "alert": demand_forecast < reorder_point
    }

def train_and_compare_models(df_raw: pd.DataFrame, target_col: str = 'money', models_config: dict = None):
    """
    Treina múltiplos modelos em dados DIÁRIOS (agrupados).
    Isso permite comparar o Prophet com XGBoost de forma justa (Faturamento Diário).
    """
    from sklearn.model_selection import train_test_split
    
    # 1. AGREGA OS DADOS POR DIA (Crucial para séries temporais)
    # O XGBoost preverá o total do dia, e o Prophet também.
    df_daily = df_raw.groupby('date')[target_col].sum().reset_index()
    df_daily = df_daily.sort_values('date').reset_index(drop=True)
    
    # Cria features numéricas para os modelos baseados em árvore
    df_daily['day_of_week'] = df_daily['date'].dt.dayofweek
    df_daily['month'] = df_daily['date'].dt.month
    df_daily['day'] = df_daily['date'].dt.day
    
    # Para o Prophet, a data fica na coluna 'ds'
    df_daily['ds'] = df_daily['date']
    df_daily['y'] = df_daily[target_col]
    
    # Separação Treino/Teste cronológica
    split_idx = int(len(df_daily) * 0.8)
    train_df = df_daily.iloc[:split_idx]
    test_df = df_daily.iloc[split_idx:]
    
    # Features para os modelos scikit-learn
    features = ['day_of_week', 'month', 'day']
    X_train, y_train = train_df[features], train_df['y']
    X_test, y_test = test_df[features], test_df['y']
    
    results = {}
    trained_models = {}
    
    for model_name, config in models_config.items():
        try:
            if model_name == 'Prophet':
                # O Prophet usa ds e y
                model = Prophet(**config)
                model.fit(train_df[['ds', 'y']])
                
                # Previsão nos dados de teste
                forecast = model.predict(test_df[['ds']])
                preds = forecast['yhat'].values
                
            else:
                # Modelos tradicionais
                if model_name == 'XGBoost':
                    model = xgb.XGBRegressor(**config)
                elif model_name == 'Gradient Boosting':
                    model = GradientBoostingRegressor(**config)
                elif model_name == 'Random Forest':
                    model = RandomForestRegressor(**config)
                elif model_name == 'Regressão Linear':
                    model = LinearRegression(**config)
                else:
                    continue
                    
                model.fit(X_train, y_train)
                preds = model.predict(X_test)
            
            # Calcula Métricas
            mae = mean_absolute_error(y_test, preds)
            rmse = np.sqrt(mean_squared_error(y_test, preds))
            r2 = r2_score(y_test, preds)
            
            results[model_name] = {
                'MAE': round(mae, 2),
                'RMSE': round(rmse, 2),
                'R²': round(r2, 4)
            }
            trained_models[model_name] = model
            
        except Exception as e:
            results[model_name] = {'Erro': str(e)}
            
    return results, trained_models