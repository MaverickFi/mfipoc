import pandas as pd
import numpy as np
import random
import logging

# Set up logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

source_root_path = '/root/projects/depositai/esho/esho_abm/data/'
source_file_path = source_root_path + 'depositor_clean_base.csv'
target_file_path = source_root_path + 'depositor_with_history.csv'

# Read the original CSV
df = pd.read_csv(source_file_path)

# For each row, generate 40 periods of deposits around the balance value
for index, row in df.iterrows():
    balance = row['balance']
    
    # Generate 40 values around the balance
    mean = balance
    std_dev = balance * 0.2  # 20% standard deviation
    
    # Generate deposits for P1-P40
    for period in range(1, 41):
        # Generate a value that can't be negative
        deposit = max(0, random.normalvariate(mean, std_dev))
        df.at[index, f'P{period}'] = round(deposit, 2)

# Save the updated DataFrame
df.to_csv(target_file_path, index=False)
logger.info("Deposit history generated and saved to depositor_with_history.csv")
