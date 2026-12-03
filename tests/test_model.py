# tests/test_model.py
import pytest
import pandas as pd
import numpy as np
from src.model_trainer import load_model_safely, MODELS_DIR
import os

# Mock de features esperadas (substitua pelas reais do seu projeto)
EXPECTED_FEATURES = ['hour', 'day_of_week', 'price_vs_rolling_mean']

def test_model_load_safely():
    """Testa se o modelo carrega sem crashar."""
    try:
        # Tenta carregar o XGBoost (ajuste o nome se necessário)
        model = load_model_safely("xgboost", EXPECTED_FEATURES)
        assert model is not None
    except FileNotFoundError:
        pytest.skip("Modelo não encontrado no registry ainda.")

def test_model_prediction_shape():
    """Testa se a predição retorna o formato esperado."""
    model = load_model_safely("xgboost", EXPECTED_FEATURES)
    
    # Cria um DataFrame dummy com as features esperadas
    dummy_input = pd.DataFrame([{
        'hour': 14,
        'day_of_week': 2,
        'price_vs_rolling_mean': 1.05
    }])
    
    prediction = model.predict(dummy_input)
    assert len(prediction) == 1

def test_promote_logic():
    """
    Simula a comparação entre modelo atual e novo (P1.4).
    Regra de negócio: Se o erro (MAE) do novo for menor que o atual, promove.
    """
    current_mae = 0.15
    new_mae = 0.12
    
    def should_promote(current_score, new_score):
        return new_score < current_score
        
    assert should_promote(current_mae, new_mae) == True