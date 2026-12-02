import streamlit as st
from subprocess import call
from sqlite3 import connect
from plotly.graph_objs import Figure
from PIL import Image


def run_pipeline():
    """Run the pipeline script using subprocess."""
    call(['python', 'src/pipeline.py'])


def read_predictions_from_sql() -> DataFrame:
    conn = connect('sales_data.db')
    df = pd.read_sql_query("SELECT * FROM predictions", conn)
    conn.close()
    return df


def plot_predictions(df: DataFrame):
    fig = Figure(data=[go.Scatter(x=df['date'], y=df['forecasted_sales'], mode='lines')])
    st.plotly_chart(fig)


# Load logo image
logo_path = 'logo-cafeteria-Aufredo-PNG.png'
logo_image = Image.open(logo_path)

st.markdown(
    """
    <style>
        body {
            font-family: Arial, sans-serif;
            background-color: #F4F1EA;
            margin: 0;
            padding: 2rem;
            color: #5A5A5A;
        }
        .container {
            max-width: 800px;
            margin: 0 auto;
            background-color: white;
            padding: 2rem;
            border-radius: 8px;
            box-shadow: 0 0 10px rgba(0, 0, 0, 0.1);
        }
        .section {
            margin-bottom: 2rem;
        }
        .section h2 {
            color: #8B7355;
            border-bottom: 2px solid #8B7355;
            padding-bottom: 0.5rem;
        }
        pre {
            background-color: #f4f4f4;
            padding: 1rem;
            border-radius: 4px;
            font-family: monospace;
        }
    </style>
    """,
    unsafe_allow_html=True
)

st.title("Smart Retail & Operations Copilot")

# Display logo
st.image(logo_image, caption='Aufredo', use_column_width=True)


with st.sidebar:
    st.header("Nestlé OAK")
    if st.button('Simular Novo Dia de Vendas'):
        run_pipeline()
        st.experimental_rerun()

tab1, tab2, tab3, tab4 = st.tabs(["Previsão", "Estoque", "Escala 5x2", "Tributário"])

with tab1:
    st.header("Previsão")
    predictions_df = read_predictions_from_sql()
    plot_predictions(predictions_df)

# Implement other tabs as needed
