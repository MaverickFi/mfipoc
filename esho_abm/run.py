import logging
from bank_system_model import BankSystemModel
# from IR import InterestRateMechanism
# import plotly.express as px
import toml
from tqdm import tqdm
from datetime import datetime
import pandas as pd
import sys
import os



"""
This is the main module for the MaverickFi ABM.
It is used to run the model and collect the data output.

The model is run using the run() function, while the data is exported using the export_data() function.
The data is exported in either csv or xlsx format, depending on the output_format parameter in the model_config file.

Logging is also used to record the model run in a log file. 
The logger is set to INFO level, and the log file is named mfi_model.log.
"""


# Set up root logger object
logger = logging.getLogger(__name__)

# Set today's date as string
date_str = str(datetime.today())


def load_config():
    # Get the absolute path to the project root directory
    project_root = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
    
    config_paths = [
        '/config/config.toml',  # K8s ConfigMap mount point
        os.getenv('ESHO_CONFIG_PATH'),  # Environment variable
        os.path.join(project_root, 'config', 'config.toml'),  # Local config directory
        os.path.join(project_root, 'esho_abm', 'config', 'config.toml'),  # Inside esho_abm
        'config.toml',  # Current directory
    ]
    
    for path in config_paths:
        if path and os.path.exists(path):
            logger.info(f"Loading config from: {path}")
            return toml.load(path)
    
    # If no config is found, log all attempted paths
    logger.error("Could not find config.toml in any of these locations:")
    for path in config_paths:
        if path:
            logger.error(f"- {path}")
    
    raise FileNotFoundError("Could not find config.toml in any of the expected locations")


def run_with_progress(num_steps):
    """
    Runs the model with a progress bar.
    """
    # Logging configuration
    if config['logging']['active']:
        # Create logs directory if it doesn't exist
        log_dir = config['logging']['directory']
        os.makedirs(log_dir, exist_ok=True)
        
        log_filename = os.path.join(
            log_dir,
            f"datalog_{date_str[:10]}_{config['model']['number_of_banks']}.log"
        )
        
        logging.basicConfig(
            level=logging.INFO,
            format='%(asctime)s - %(name)s - %(levelname)s - %(message)s',
            filename=log_filename
        )
        logger = logging.getLogger(__name__)

        # Add console handler for INFO level logs
        console_handler = logging.StreamHandler(sys.stdout)
        console_handler.setLevel(logging.INFO)
        console_handler.setFormatter(logging.Formatter('%(asctime)s - %(name)s - %(levelname)s - %(message)s'))
        logger.addHandler(console_handler)

        logger.info('Logging started')

    model_run = BankSystemModel(config, bank_dfs)

    with tqdm(total=num_steps, desc="Running Model") as progress_bar:
        for _ in range(config['model']['simulation_runtime']):
            model_run.step()
            progress_bar.update(1)
        logger.info("Simulation completed")

    logging.info('Model run finished.')
    return model_run






if __name__ == "__main__":
    # instantiate with config.toml 
    # config = toml.load("config.toml")
    # config = toml.load(os.environ.get("ESHO_CONFIG_PATH"))

    config = load_config()
    depositor_data_path = config['data_input']['depositor_data_path']

    logger.info(f"Config loaded: {config}")
    logger.info(f"Depositor data path: {depositor_data_path}")
    logger.info("Starting the BankModel ABMsimulation")

    date_str = str(datetime.today())

    # load datasets 

    def read_csv_depositor_data(filename:str):
        """
        Reads the CSV file at filename and returns a pandas dataframe.

        Returns:
            df (pandas.DataFrame): A dataframe containing the data from the CSV file.
        """
        df = pd.read_csv(filename)
        return df

    def read_csv_depositor_data_multiple_banks(filename:str):
        """
        Reads the CSV file at filename and returns a generator object of pandas dataframes.
        Each dataframe contains data for a unique bank.

        Returns:
            generator object: A generator object of pandas dataframes.
        """
        df = pd.read_csv(filename)
        # make unique dfs's based on number of unique categorical vals in  'bank_id' column
        unique_bank_ids = df['bank_id'].unique()
        for bank_id in unique_bank_ids:
            df_bank = df[df['bank_id'] == bank_id]
            yield df_bank
        logger.info(f"Created {len(unique_bank_ids)} unique dataframes from {filename}")
        logger.info(f"Unique bank ids: {unique_bank_ids}")
        logger.info(f"df_bank.head(): {df_bank.head()}")
        

    if config['model']['number_of_banks'] == 1:
        bank_dfs = read_csv_depositor_data(depositor_data_path)
        logger.info(f"Depositor data loaded for single bank model: {bank_dfs.head()}")

    # elif config['model']['number_of_banks'] > 1:
    #     depositor_data_multiple_banks = read_csv_depositor_data_multiple_banks('data/train_sample_multiple_banks.csv')
    #     logger.info(f"Depositor data loaded for multiple bank model. Generator object created.")
    #     # Iterate over the generator to get each DataFrame
    #     bank_dfs = []
    #     for bank_df in depositor_data_multiple_banks:
    #         print(bank_df.head())
    #         # store each bank_df in bank_dfs
    #         bank_dfs.append(bank_df)
    #     logger.info(f"Bank dataframes loaded: {bank_dfs[0].head()}. Total number of bank dataframes: {len(bank_dfs)}.")
    
    else:
        raise ValueError("Invalid number of banks specified in config.toml")

    # model = BankSystemModel(config, bank_dfs)
    run_with_progress(num_steps=config['model']['simulation_runtime'])

    
  