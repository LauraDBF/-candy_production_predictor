
from mock_ingestion import simulate_new_day
from train_model import main as train_main


def run_pipeline():
    """Orchestrates the pipeline: simulates new day, trains model, and prints success messages."""
    try:
        # Simulate a new day's sales data
        print("Simulating new day...")
        simulate_new_day()
        
        # Train the model
        print("Training the model...")
        train_main()
        
        # Print success message
        print("Pipeline completed successfully!")
    except Exception as e:
        print(f"An error occurred: {e}")


if __name__ == "__main__":
    run_pipeline()