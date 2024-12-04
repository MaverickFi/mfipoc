import pytest
import os

from ..run import load_config, read_csv_depositor_data

def test_load_config():
    """
    Test that the config is loaded correctly.
    """
    config = load_config()
    assert config is not None
    assert 'data_input' in config
    assert 'model' in config

def test_load_depositor_data():
    """
    Test that the depositor data is loaded correctly.
    """
    config = load_config()
    depositor_data_path = config['data_input']['depositor_data_path']
    depositor_data = read_csv_depositor_data(depositor_data_path)
    assert depositor_data is not None
    assert not depositor_data.empty

# Commenting out this test for now as it requires full model setup
# def test_run_with_progress():
#     """
#     Test that the model runs correctly.
#     """
#     config = load_config()
#     run_with_progress(num_steps=config['model']['simulation_runtime'])
#     assert True

# # Read the CSV
# sample_depositor_data = pd.read_csv(data_path)

# dummy_model = BankSystemModel(config, bank_dfs)

# def test_depositor_csv():
#     depositor = DepositorCSV(unique_id=1, model=dummy_model, depositor_raw_data=sample_depositor_data.iloc[0])
#     assert depositor.unique_id == 1
#     assert depositor.age == 58
#     assert depositor.job == 'management'
#     assert depositor.marital == 'married'
#     assert depositor.education == 'tertiary'
#     assert depositor.default == 'no'
#     assert depositor.balance == 2143
#     assert depositor.housing == 'yes'
#     assert depositor.loan == 'no'
#     assert depositor.contact == 'unknown'
#     assert depositor.day == 5
#     assert depositor.month == 'may'
#     assert depositor.duration == 261
#     assert depositor.campaign == 1
#     assert depositor.pdays == -1
#     assert depositor.previous == 0
#     assert depositor.poutcome == 'unknown'
#     assert depositor.y == 'no'