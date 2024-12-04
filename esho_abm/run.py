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

    
    


# def run_with_progress(num_steps):
#     """
#     Runs the model with a progress bar.

#     Args:
#         num_steps (int): The number of steps to run the model.

#     Returns:
#         model_run: The model object.
#     """
    

#     # Logging configuration
#     if config['logging']['active']:
#         log_filename = f"{config['logging']['directory']}datalog_{date_str[:10]}_{config['model']['number_of_banks']}.log"
#         logging.basicConfig(level=logging.INFO,
#                             format='%(asctime)s - %(name)s - %(levelname)s - %(message)s',
#                             filename=log_filename)
#         logger = logging.getLogger(__name__)

#         # Add console handler for INFO level logs
#         console_handler = logging.StreamHandler(sys.stdout)
#         console_handler.setLevel(logging.INFO)
#         console_handler.setFormatter(logging.Formatter('%(asctime)s - %(name)s - %(levelname)s - %(message)s'))
#         logger.addHandler(console_handler)

#         logger.info('Logging started')

#     model_run = BankSystemModel(config)

#     with tqdm(total=num_steps, desc="Running Model") as progress_bar:
#         for _ in range(config['model']['simulation_runtime']):
#             model_run.step()
#             progress_bar.update(1)
#             # logger.info(f"Completed step {_+1}")
#         logger.info("Simulation completed")

#     logging.info('Model run finished.')
#     return model_run
    



    # # To visualize the results.
    # model.datacollector.get_model_vars_dataframe().plot(figsize=(10, 6))
    # # plot with plotly
    # fig = px.line(model.datacollector.get_model_vars_dataframe(), y=['num_banks', 'num_firms', 'num_households'], x=model.datacollector.get_model_vars_dataframe().index)
    # fig.show()

# ////////

# imports 







# def export_ev_data(model, format) -> None:
#     run_stats = model.datacollector.get_model_vars_dataframe()
#     run_stats = run_stats.explode(list('abcdefghijk'))
#     if format == 'csv':
#         run_stats.to_csv(cfg.DATA_PATH + 'data_' + date_str[0:10] + '_' + str(cfg.no_evs) + '_EV_agent_model_output.csv')
#         print('Model data exported to csv')
#         logging.info('Model data exported to csv')
#     elif format == 'xlsx' or 'xls':
#         run_stats.to_excel(cfg.DATA_PATH + 'data_' + date_str[0:10] + '_' + str(cfg.no_evs) + '_EV_agent_model_output.xlsx', index=False)
#         print('Model data exported to xlsx')
#         logging.info('Model data exported to xlsx')

# def export_cs_data(model, format) -> None:
#     cs_data = model.cs_datacollector.get_model_vars_dataframe()
#     # cs_data = cs_data.explode(list('hij'))
#     if format == 'csv':
#         cs_data.to_csv(cfg.DATA_PATH + 'cs_data_' + date_str[0:10] + '_' + str(model.no_css) + '_CS_agent_model_output.csv')
#         print('CS data exported to csv')
#         logging.info('CS data exported to csv')
#     elif format == 'xlsx' or 'xls':
#         cs_data.to_excel(cfg.DATA_PATH + 'cs_data_' + date_str[0:10] + '_' + str(model.no_css) + '_CS_agent_model_output.xlsx', index=False)
#         print('CS data exported to xlsx')
#         logging.info('CS data exported to xlsx')

# def export_ev_params(model) -> None:
#     """Export EV agent parameters to csv."""
#     rows = []
#     if cfg.ev_variants == 'single':
#         # Iterate through each EV instance and store its parameters as a row
#         for ev in model.evs:
#             row = {
#                 'ev': ev.unique_id,
#                 'inc_margin': ev.inc_margin,
#                 'dec_margin': ev.dec_margin,
#                 'inc_queue': ev.inc_margin_queue,
#                 'max_battery': ev.max_battery,
#                 'orig_pref_price': ev.orig_pref_price,
#                 'current_pref_price': ev.current_pref_price,
#                 'ev_consumption_rate': ev.ev_consumption_rate,
#                 '_speed': ev._speed,
#                 'start_time': ev.start_time,
#                 '_soc_usage_thresh': ev._soc_usage_thresh,
#                 'range_anxiety': ev.range_anxiety,
#                 'cust_sat': ev.customer_satisfaction,
#                 'to_book': ev.to_book,
#                 'dead_counter': ev.dead_counter,
#                 'charge_counter': ev.charge_counter,
#                 'deadinterventionenergy':ev.dead_intervention_energy,
#                 'chargeinterventionenergy':ev.charge_intervention_energy,
#                 'provider_preference':ev.provider_pref,
#             }
#             if cfg.overnight_charging == True:
#                 row['to_home_charge'] = ev.home_charge_flag
#             rows.append(row)
        
#             # Create a DataFrame from the list of rows
#             df = pd.DataFrame(rows, columns=['ev', 'inc_margin', 'dec_margin', 'inc_queue', 'max_battery', 'orig_pref_price', 'current_pref_price', 'ev_consumption_rate',
#                                             '_speed', 'start_time', '_soc_usage_thresh', 'range_anxiety', 'cust_sat', 'to_book', 'dead_counter', 'charge_counter', 
#                                             'deadinterventionenergy', 'chargeinterventionenergy', 'provider_preference', 'to_home_charge'])
#             # df = pd.DataFrame(rows, columns=['ev', 'inc_margin', 'dec_margin', 'inc_queue', 'max_battery', 'pref_price', 'ev_consumption_rate', '_speed', 'start_time', '_soc_usage_thresh', 'range_anxiety'])
    
    
#     else:
#         # Iterate through each EV instance and store its parameters as a row
#         logging.info(f"Multiple EV variants used in model run")
#         for ev in model.evs:
#             row = {
#                 'ev': ev.unique_id,
#                 'name': ev._name,
#                 'inc_margin': ev.inc_margin,
#                 'dec_margin': ev.dec_margin,
#                 'inc_queue': ev.inc_margin_queue,
#                 'max_battery': ev.max_battery,
#                 'pref_price': ev.pref_price,
#                 'ev_consumption_rate': ev.ev_consumption_rate,
#                 '_speed': ev._speed,
#                 'start_time': ev.start_time,
#                 '_soc_usage_thresh': ev._soc_usage_thresh,
#                 'range_anxiety': ev.range_anxiety,
#                 'cust_sat': ev.customer_satisfaction,
#                 'to_book': ev.to_book,
#                 'dead_counter': ev.dead_counter,
#                 'charge_counter': ev.charge_counter,
#                 'deadinterventionenergy':ev.dead_intervention_energy,
#                 'chargeinterventionenergy':ev.charge_intervention_energy,
#                 'provider_preference':ev.provider_pref,
#                 'to_home_charge': ev.home_charge_flag,
#             }
#             rows.append(row)
        
#         # Create a DataFrame from the list of rows
#             df = pd.DataFrame(rows, columns=['ev', 'name', 'inc_margin', 'dec_margin', 'inc_queue', 'max_battery', 'pref_price', 'ev_consumption_rate', 
#                                              '_speed', 'start_time', '_soc_usage_thresh', 'range_anxiety', 'cust_sat', 'to_book', 'dead_counter', 'charge_counter', 
#                                              'deadinterventionenergy', 'chargeinterventionenergy'  'provider_preference', 'to_home_charge'])

#     # Save the DataFrame to a CSV file
#     df.to_csv(cfg.DATA_PATH + 'data_' + date_str[0:10] + '_' + str(cfg.no_evs) + 'ev_params.csv', index=False)

# def export_location_data(model, format) -> None:
#     run_stats = model.loc_datacollector.get_model_vars_dataframe()
#     # run_stats = run_stats.explode(list('abcdefghi'))
#     if format == 'csv':
#         run_stats.to_csv(cfg.DATA_PATH + 'data_' + date_str[0:10] + '_' + str(cfg.no_evs) + '_Loc_agent_model_output.csv')
#         print('Model location data exported to csv')
#         logging.info('Model data exported to csv')
#     elif format == 'xlsx' or 'xls':
#         run_stats.to_excel(cfg.DATA_PATH + 'data_' + date_str[0:10] + '_' + str(cfg.no_evs) + '_Loc_agent_model_output.xlsx', index=False)
#         print('Model location data exported to xlsx')
#         logging.info('Model data exported to xlsx')

# def export_route_data(model, format) -> None:
#     run_stats = model.route_datacollector.get_model_vars_dataframe()
#     if format == 'csv':
#         run_stats.to_csv(cfg.DATA_PATH + 'data_' + date_str[0:10] + '_' + str(cfg.no_evs) + '_route_data.csv')
#         print('Model route data exported to csv')
#         logging.info('Model data exported to csv')
#     elif format == 'xlsx' or 'xls':
#         run_stats.to_excel(cfg.DATA_PATH + 'data_' + date_str[0:10] + '_' + str(cfg.no_evs) + '_route_data.xlsx', index=False)
#         print('Model route data exported to xlsx')
#         logging.info('Model data exported to xlsx')

# if __name__ == '__main__':
#     # model_run = run()
#     num_steps = cfg.ticks  # Number of steps from your configuration
#     model_run = run_with_progress(num_steps)
#     logging.info('Model run finished.')
#     logging.info(f"Data export initiated.")

#     # Export EV model data to csv
#     if cfg.export_data == True:
#         export_ev_data(model_run, format=cfg.ev_data_output_format)
#         logging.info('EV params data exported.')
#     # export cs records to csv
#     if cfg.export_cs_data == True:
#         export_cs_data(model_run, format=cfg.cs_data_output_format)
#         logging.info('CS data exported.')
#     # Export EV model parameters to csv
#     if cfg.export_ev_params == True:
#         export_ev_params(model_run)
#         logging.info('EV parameters exported.')
#     # Export location model parameters to csv
#     if cfg.export_location_data == True:
#         export_location_data(model_run, format=cfg.location_data_output_format)
#         logging.info('Location data exported.')

#     # Export route data to csv
#     if cfg.export_route_data == True:
#         export_route_data(model_run, format=cfg.route_data_output_format)
#         logging.info('Route data exported.')

#     logging.info("\nEnd of data export.")
