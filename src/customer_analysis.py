import pandas as pd
from pathlib import Path
from src.database import save_dataframe

def generate_customer_insights():
    """Lê o CSV bruto e gera as tabelas de recorrência e horários."""
    base_dir = Path(__file__).resolve().parent.parent
    file_path = base_dir / "data" / "raw" / "index_1.csv"
    
    if not file_path.exists():
        print("Arquivo index_1.csv não encontrado.")
        return

    df = pd.read_csv(file_path)
    df['datetime'] = pd.to_datetime(df['datetime'], errors='coerce')
    df = df.dropna(subset=['datetime', 'money'])

    # 1. Análise de Recorrência (Clientes com Cartão)
    # Filtra apenas quem pagou com cartão e agrupa por ID do cartão
    df_card = df[df['cash_type'] == 'card'].copy()
    clientes = df_card.groupby('card').agg(
        total_gasto=('money', 'sum'),
        total_compras=('money', 'count'),
        ultima_compra=('datetime', 'max')
    ).reset_index().sort_values(by='total_gasto', ascending=False)
    
    save_dataframe(clientes, 'customer_analysis')
    print("Tabela de recorrência de clientes gerada.")

    # 2. Análise de Horários (Vendas por Hora e Produto)
    df['hour'] = df['datetime'].dt.hour
    horarios = df.groupby(['hour', 'coffee_name']).agg(
        total_money=('money', 'sum')
    ).reset_index()
    
    save_dataframe(horarios, 'hourly_sales')
    print("Tabela de vendas por horário gerada.")

if __name__ == "__main__":
    generate_customer_insights()