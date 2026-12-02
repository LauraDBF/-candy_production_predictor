import json
import joblib
import pandas as pd
import numpy as np
from pathlib import Path
from prophet import Prophet
from xgboost import XGBRegressor
from sklearn.metrics import mean_absolute_error, mean_squared_error
from src.database import read_dataframe, save_dataframe

def create_time_features(df: pd.DataFrame) -> pd.DataFrame:
    df = df.copy()
    df['dayofweek'] = df['ds'].dt.dayofweek
    df['month'] = df['ds'].dt.month
    df['dayofyear'] = df['ds'].dt.dayofyear
    df['quarter'] = df['ds'].dt.quarter
    return df

def train_all_models() -> pd.DataFrame:
    base_dir = Path(__file__).resolve().parent.parent
    config_path = base_dir / "config" / "bootstrap.json"
    model_dir = base_dir / "models"
    model_dir.mkdir(parents=True, exist_ok=True)
    
    with open(config_path, 'r') as f:
        config = json.load(f)
        
    df_hist = read_dataframe('historical_sales')
    if df_hist.empty:
        print("Erro: Sem dados.")
        return pd.DataFrame()

    df_hist['ds'] = pd.to_datetime(df_hist['ds'], format='mixed') #teste
    df_hist = df_hist.sort_values('ds')
    
    horizon = config.get('forecast_horizon_days', 14)
    models_to_run = config.get('models_to_run', ['prophet'])
    
    # SEPARAÇÃO DE TREINO E TESTE (Holdout de 20%)
    split_idx = int(len(df_hist) * 0.8)
    train_df = df_hist.iloc[:split_idx].copy()
    test_df = df_hist.iloc[split_idx:].copy()
    
    all_forecasts = []
    metrics_list = []

    for model_name in models_to_run:
        print(f"--- Treinando modelo: {model_name.upper()} ---")
        params = config.get('models_config', {}).get(model_name, {})
        
        if model_name == "prophet":
            model = Prophet(**params)
            model.fit(train_df) # Treina só com 80%
            
            # Previsão para o período de teste (para calcular métricas)
            future_test = model.make_future_dataframe(periods=len(test_df))
            forecast_test = model.predict(future_test)
            preds_test = forecast_test.iloc[-len(test_df):]['yhat'].values
            
            # Calcula Métricas
            mae = mean_absolute_error(test_df['y'], preds_test)
            mape = np.mean(np.abs((test_df['y'] - preds_test) / test_df['y'])) * 100
            
            metrics_list.append({
                'model_name': model_name, 'mae': mae, 'mape': mape,
                'train_size': len(train_df), 'test_size': len(test_df)
            })
            
            # Retreina com 100% para a previsão futura real
            model_full = Prophet(**params)
            model_full.fit(df_hist)
            joblib.dump(model_full, model_dir / f'{model_name}_model.pkl')
            
            future = model_full.make_future_dataframe(periods=horizon)
            forecast = model_full.predict(future)
            
            result_df = forecast[['ds', 'yhat', 'yhat_lower', 'yhat_upper']].copy()
            result_df['model_name'] = model_name
            
            # Dados de validação para o Dashboard
            val_df = pd.DataFrame({'ds': test_df['ds'], 'y_real': test_df['y'], 'y_pred': preds_test})
            val_df['model_name'] = model_name
            save_dataframe(val_df, f'validation_{model_name}')

        elif model_name == "xgboost":
            df_features = create_time_features(train_df)
            X_train = df_features[['dayofweek', 'month', 'dayofyear', 'quarter']]
            y_train = df_features['y']
            
            test_features = create_time_features(test_df)
            X_test = test_features[['dayofweek', 'month', 'dayofyear', 'quarter']]
            
            model = XGBRegressor(**params)
            model.fit(X_train, y_train)
            
            preds_test = model.predict(X_test)
            mae = mean_absolute_error(test_df['y'], preds_test)
            mape = np.mean(np.abs((test_df['y'] - preds_test) / test_df['y'])) * 100
            
            metrics_list.append({
                'model_name': model_name, 'mae': mae, 'mape': mape,
                'train_size': len(train_df), 'test_size': len(test_df)
            })
            
            # Retreina com 100%
            df_full_features = create_time_features(df_hist)
            X_full = df_full_features[['dayofweek', 'month', 'dayofyear', 'quarter']]
            model_full = XGBRegressor(**params)
            model_full.fit(X_full, df_hist['y'])
            joblib.dump(model_full, model_dir / f'{model_name}_model.pkl')
            
            future_dates = pd.date_range(start=df_hist['ds'].max() + pd.Timedelta(days=1), periods=horizon)
            future_df = pd.DataFrame({'ds': future_dates})
            future_features = create_time_features(future_df)
            X_future = future_features[['dayofweek', 'month', 'dayofyear', 'quarter']]
            
            preds = model_full.predict(X_future)
            result_df = pd.DataFrame({
                'ds': future_dates, 'yhat': preds,
                'yhat_lower': preds * 0.85, 'yhat_upper': preds * 1.15,
                'model_name': model_name
            })
            
            val_df = pd.DataFrame({'ds': test_df['ds'], 'y_real': test_df['y'], 'y_pred': preds_test})
            val_df['model_name'] = model_name
            save_dataframe(val_df, f'validation_{model_name}')
            
        all_forecasts.append(result_df)

    if all_forecasts:
        final_forecast = pd.concat(all_forecasts, ignore_index=True)
        save_dataframe(final_forecast, 'predictions')
        
    if metrics_list:
        save_dataframe(pd.DataFrame(metrics_list), 'model_metrics')
        
    print("Modelos treinados, validados e previsões salvas.")
    return None