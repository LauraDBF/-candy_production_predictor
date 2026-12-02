
import numpy as np
from datetime import datetime, timedelta
from pandas import read_sql_query, DataFrame
from sqlite3 import connect


def simulate_new_day(conn: sqlite3.Connection):
    """Simulate sales for 'today' by generating a new record based on historical data and insert it into new_sales table."""
    # Connect to SQLite database
    conn = connect('sales_data.db')

    # Read historical sales data
    df = read_sql_query("SELECT * FROM historical_sales ORDER BY date DESC LIMIT 10", conn)
    
    # Calculate mean and std deviation of the last 10 days for simulation
    if len(df) > 0:
        mean_sales = np.mean(df['sales'])
        std_dev = np.std(df['sales'])

        # Simulate new sales with some random noise
        new_sales = np.random.normal(mean_sales, std_dev)
        
        # Get today's date and insert into new_sales table
        today = datetime.now().strftime('%Y-%m-%d')
        conn.execute("INSERT INTO new_sales (date, sales) VALUES (?, ?)", (today, new_sales))
        conn.commit()

    # Close connection
    conn.close()


if __name__ == "__main__":
    simulate_new_day()