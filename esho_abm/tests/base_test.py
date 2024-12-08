import sys
import os
from pathlib import Path
import toml
import logging
from tqdm import tqdm

# Add the parent directory to Python path
sys.path.append(str(Path(__file__).parent.parent))

from run import load_config, read_csv_depositor_data, run_with_progress
from bank_system_model import BankSystemModel

# Set up root logger object
logger = logging.getLogger(__name__)

# Create a test config file - adjust these values to match your needs
TEST_CONFIG = {
    "data_input": {
        "depositor_data_path": str(Path(__file__).parent / "test_data.csv")  # Will create this file next
    },
    "model": {
        "simulation_runtime": 3,  # Small number for quick tests
        "number_of_banks": 1,
        "number_of_depositors": "csv"
    },
    "exogenous": {
        "interest_rate_static": 0.05,
        "bank_safety_static": 0.95,
        "interest_rate_dynamic_10": [0.05, 0.05, 0.05, 0.05, 0.05, 0.05, 0.05, 0.05, 0.05, 0.05]
    },
    "bank_agent": {
        "initial_reserves": 1000,
        "deposit_level": 1000
    },
    "mft_system": {
        "mft_agg_deposit_level": 1000,
        "interest_rate": 0.05,
        "withdrawal_rate": 0.02,
        "mft_conservative_w_r": 20,
        "mft_ratechaser_w_r": 20,
        "mft_casual_w_r": 20
    },
    "depositor_agent": {
        "initial_deposit": 100
    },
    "depositor_csv_agent_bank_0": {
        "depositor_type_split_conservative_saver": 0.2,
        "depositor_type_split_rate_chaser": 0.2,
        "depositor_type_split_casual_depositor": 0.6
    },
    "optional": {
        "export_data": False,
        "export_data_format": "csv",
        "export_data_directory": str(Path(__file__).parent / "test_output")
    },
    "logging": {
        "active": False,
        "directory": str(Path(__file__).parent / "test_logs")
    },
    "data_output": {
        "export_data": False,
        "export_data_format": "csv",
        "export_data_directory": str(Path(__file__).parent / "test_output")
    }
}

def setup_module():
    """Create test config file and test data before running tests"""
    # Create test config
    test_config_path = Path(__file__).parent / "config.toml"
    with open(test_config_path, "w") as f:
        toml.dump(TEST_CONFIG, f)
    
    # Create test data CSV
    import pandas as pd
    test_data = pd.DataFrame({
        'age': [30, 40],
        'job': ['management', 'technician'],
        'marital': ['married', 'single'],
        'education': ['tertiary', 'secondary'],
        'default': ['no', 'no'],
        'balance': [1000, 2000],
        'housing': ['yes', 'no'],
        'loan': ['no', 'yes'],
        'contact': ['cellular', 'telephone'],
        'day': [5, 10],
        'month': ['may', 'jun'],
        'duration': [200, 300],
        'campaign': [1, 2],
        'pdays': [-1, 10],
        'previous': [0, 1],
        'poutcome': ['unknown', 'success'],
        'y': ['no', 'yes']
    })
    test_data.to_csv(Path(__file__).parent / "test_data.csv", index=False)

def teardown_module():
    """Clean up test files after tests"""
    # Remove test config
    test_config_path = Path(__file__).parent / "config.toml"
    if test_config_path.exists():
        test_config_path.unlink()
    
    # Remove test data
    test_data_path = Path(__file__).parent / "test_data.csv"
    if test_data_path.exists():
        test_data_path.unlink()
    
    # Remove test logs directory if it exists
    test_logs_path = Path(__file__).parent / "test_logs"
    if test_logs_path.exists():
        import shutil
        shutil.rmtree(test_logs_path)

# Update load_config to use test config in tests
def load_test_config():
    return TEST_CONFIG

# Mock the load_config function for tests
import run
run.load_config = load_test_config

def test_load_config():
    """Test that the config is loaded correctly."""
    config = load_config()
    assert config is not None
    assert 'data_input' in config
    assert 'model' in config
    assert config['model']['number_of_banks'] == 1

def test_load_depositor_data():
    """Test that the depositor data is loaded correctly."""
    depositor_data_path = TEST_CONFIG['data_input']['depositor_data_path']
    depositor_data = read_csv_depositor_data(depositor_data_path)
    assert depositor_data is not None
    assert not depositor_data.empty
    assert len(depositor_data) == 2  #2 test records

def test_run_with_progress():
    """Test that the model runs correctly."""
    # run_with_progress(num_steps=TEST_CONFIG['model']['simulation_runtime'])
    bank_dfs = read_csv_depositor_data(Path(__file__).parent / "test_data.csv")
    model_run = BankSystemModel(TEST_CONFIG, bank_dfs)

    with tqdm(total=TEST_CONFIG['model']['simulation_runtime'], desc="Running Model") as progress_bar:
        for _ in range(TEST_CONFIG['model']['simulation_runtime']):
            model_run.step()
            progress_bar.update(1)
        print("Simulation completed")

    print('Test: Model run finished.')
    assert True