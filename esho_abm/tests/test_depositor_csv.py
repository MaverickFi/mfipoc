import pytest
import pandas as pd
import sys
import os
import toml
from run import bank_dfs
sys.path.append(os.path.abspath(os.path.join(os.path.dirname(__file__), "../")))

print(sys.path)

config = toml.load("./esho_abm/config.toml")

from esho_abm.agents.depositor_csv_agent import DepositorCSV
from esho_abm.bank_system_model import BankSystemModel

# Get the directory of the current script
current_dir = os.path.dirname(os.path.abspath(__file__))
data_path = os.path.join(current_dir, '../data/train_sample.csv')

# Read the CSV
sample_depositor_data = pd.read_csv(data_path)

dummy_model = BankSystemModel(config, bank_dfs)

def test_depositor_csv():
    depositor = DepositorCSV(unique_id=1, model=dummy_model, depositor_raw_data=sample_depositor_data.iloc[0])
    assert depositor.unique_id == 1
    assert depositor.age == 58
    assert depositor.job == 'management'
    assert depositor.marital == 'married'
    assert depositor.education == 'tertiary'
    assert depositor.default == 'no'
    assert depositor.balance == 2143
    assert depositor.housing == 'yes'
    assert depositor.loan == 'no'
    assert depositor.contact == 'unknown'
    assert depositor.day == 5
    assert depositor.month == 'may'
    assert depositor.duration == 261
    assert depositor.campaign == 1
    assert depositor.pdays == -1
    assert depositor.previous == 0
    assert depositor.poutcome == 'unknown'
    assert depositor.y == 'no'