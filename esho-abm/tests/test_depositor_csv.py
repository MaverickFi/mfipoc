import pytest
import pandas as pd

from agents.depositor_csv_agent import DepositorCSV

sample_depositor_data = pd.read_csv('data/train_sample.csv')


def test_depositor_csv():
    depositor = DepositorCSV(unique_id=1, data=sample_depositor_data.iloc[0])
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