# src/customer_analysis.py
import pandas as pd

def get_top_clients_and_habits(df: pd.DataFrame, top_n: int = 5):
    """
    Analisa o comportamento dos clientes baseando-se na coluna 'card'.
    Ignora pagamentos em dinheiro (onde card é nulo).
    """
    # 1. Filtra apenas quem usou cartão (ignora nulos/cash)
    df_card = df[df['card'].notna()].copy()
    
    if df_card.empty:
        return None, None, None, None

    # 2. Agrupa por cliente (card) para encontrar os Top N
    clientes_agg = df_card.groupby('card').agg({
        'money': 'sum',
        'coffee_name': 'count'
    }).rename(columns={'money': 'Total_Gasto', 'coffee_name': 'Total_Compras'})
    
    top_clientes_ids = clientes_agg.nlargest(top_n, 'Total_Gasto').index
    df_top_clientes = clientes_agg.loc[top_clientes_ids].reset_index()
    
    # 3. Filtra o dataset original apenas para esses Top Clientes
    df_top_compras = df_card[df_card['card'].isin(top_clientes_ids)]

    # 4. Quais cafés esses top clientes mais bebem?
    cafes_top_clientes = df_top_compras['coffee_name'].value_counts().reset_index()
    cafes_top_clientes.columns = ['coffee_name', 'quantidade']

    # 5. Horário de compra desses clientes
    horario_top_clientes = df_top_compras.groupby('hour')['money'].count().reset_index()
    horario_top_clientes.columns = ['hour', 'transacoes']

    return df_top_clientes, cafes_top_clientes, horario_top_clientes, df_top_compras