
import json
from datetime import timedelta
from pandas import read_sql_query, DataFrame
from prophet import Prophet
from joblib import dump
from sqlite3 import connect


def load_bootstrap_config(file_path: str) -> dict:
    """Load the bootstrap configuration from a JSON file."""
    with open(file_path, 'r') as f:
        return json.load(f)


def train_model(df: DataFrame, config: dict) -> Prophet:
    """Train a Prophet model based on the provided dataframe and configuration."""
    model = Prophet(
        growth=config['growth'],
        n_changepoints=int(config['n_changepoints']),
        changepoint_range=float(config['changepoint_range'])
    )
    
    # Adding additional holidays, if any
    if 'holidays' in config:
        model.add_country_holidays(country_name=config['country_name'])

    # Fit the model to the historical data
    model.fit(df)
    return model


def save_model(model: Prophet, file_path: str):
    """Save a trained Prophet model to a pickle file using joblib."""
    dump(model, file_path)


def forecast_and_save_predictions(conn: sqlite3.Connection, model: Prophet, config: dict, start_date: str):
    """Forecast sales and save the predictions into the SQLite database."""
    future = model.make_future_dataframe(periods=int(config['forecast_horizon']), freq='D')
    
    # Forecast
    forecast = model.predict(future)
    
    # Filter forecast to get only the necessary data
    filtered_forecast = forecast[['ds', 'yhat']].rename(columns={'ds': 'date', 'yhat': 'forecasted_sales'})
    
    # Insert data into SQLite table
    with conn:
        to_sql(filtered_forecast, 'predictions', conn)


def main():
    """Main function to execute the pipeline."""
    # Load config
    bootstrap_config = load_bootstrap_config('bootstrap.json')
    
    # Connect to SQLite database
    conn = connect('sales_data.db')

    # Load historical data
    df = read_sql_query("SELECT * FROM historical_sales", conn)
    df['date'] = pd.to_datetime(df['date'])
    
    # Train the model
    model = train_model(df, bootstrap_config)

    # Save the trained model
    save_model(model, 'models/model_v1.pkl')

    # Forecast and save predictions
    current_date = pd.Timestamp.now().strftime('%Y-%m-%d')
    forecast_and_save_predictions(conn, model, bootstrap_config, start_date=current_date)
    
    # Close connection
    conn.close()


if __name__ == "__main__":
    main()