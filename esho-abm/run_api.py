import logging
from bank_model import BankModel
from IR import InterestRateMechanism
import toml
from tqdm import tqdm
from datetime import datetime
import sys
from fastapi import FastAPI, HTTPException
from pydantic import BaseModel
import pandas as pd
   
# Initialize FastAPI
app = FastAPI()

# Set up root logger object
logger = logging.getLogger(__name__)

# Set today's date as string
date_str = str(datetime.today())

# Model configuration
config = toml.load("config.toml")

# Define the response model for returning simulation results
class SimulationResults(BaseModel):
    message: str
    success: bool
    steps_completed: int

@app.post("/run-simulation/", response_model=SimulationResults)
def run_simulation(num_steps: int = config['model']['simulation_runtime']):
    """
    Run the model and return a success message with the number of steps completed.
    
    Args:
        num_steps (int): Number of steps to run the model (from request or config).
    
    Returns:
        SimulationResults: JSON object with the simulation details.
    """
    # Logging configuration
    if config['logging']['active']:
        log_filename = f"{config['logging']['directory']}datalog_{date_str[:10]}_{config['model']['number_of_banks']}.log"
        logging.basicConfig(level=logging.INFO,
                            format='%(asctime)s - %(name)s - %(levelname)s - %(message)s',
                            filename=log_filename)
        logger = logging.getLogger(__name__)

        # Add console handler for INFO level logs
        console_handler = logging.StreamHandler(sys.stdout)
        console_handler.setLevel(logging.INFO)
        console_handler.setFormatter(logging.Formatter('%(asctime)s - %(name)s - %(levelname)s - %(message)s'))
        logger.addHandler(console_handler)

        logger.info('Logging started')

    try:
        # Run the model
        model_run = BankModel(config, InterestRateMechanism())

        with tqdm(total=num_steps, desc="Running Model") as progress_bar:
            for _ in range(num_steps):
                model_run.step()
                progress_bar.update(1)
            logger.info("Simulation completed")

        logging.info('Model run finished.')

        # Return success response
        return {
            "message": "Simulation completed successfully.",
            "success": True,
            "steps_completed": num_steps
        }
    except Exception as e:
        logger.error(f"Error occurred during simulation: {e}")
        raise HTTPException(status_code=500, detail="An error occurred during simulation.")

@app.get("/health/")
def health_check():
    """
    Health check endpoint to verify that the API is running.
    
    Returns:
        dict: Health status of the API.
    """
    return {"status": "API is running"}

if __name__ == "__main__":
    import uvicorn
    # Start the FastAPI app
    uvicorn.run(app, host="0.0.0.0", port=8000)
