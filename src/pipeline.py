import logging
from src.data_prep import prepare_initial_data
from src.model_trainer import train_all_models
from src.database import read_dataframe

logging.basicConfig(level=logging.INFO, format='%(asctime)s - %(levelname)s - %(message)s')

def run_pipeline():
    """Executa o fluxo completo: Ingestão -> Treinamento."""
    logging.info("Iniciando pipeline de dados...")
    
    # 1. Verifica se o banco já tem dados. Se não, prepara.
    df_hist = read_dataframe('historical_sales')
    if df_hist.empty:
        logging.info("Tabela histórica vazia. Executando data_prep...")
        prepare_initial_data()
    
    # 2. Executa o treinamento de todos os modelos listados no bootstrap.json
    logging.info("Iniciando treinamento dos modelos configurados...")
    train_all_models()
    
    logging.info("Pipeline concluído com sucesso!")

if __name__ == "__main__":
    run_pipeline()