import logging
import toml
from utils.constants import MFT_DEFINITION


config = toml.load('config.toml')


logger = logging.getLogger(__name__)

class MFT:
    """
    Mean Field Type (MFT) class to represent decision making object for
    different types of depositors in the model.
    """
    def __init__(self, model, DepositorType):
        self.model = model
        # self.risk_free_rate_mechanism = RiskFreeRateMechanism(self.model.num_periods)
        # self.base_interest_rate = self.model.config['exogenous']['interest_rate_static']

        self.base_interest_rate = MFT_DEFINITION[DepositorType]['mft_interest_rate']
        self.base_deposit_level = self.model.config['bank_agent']['deposit_level']
        self.mft_deposit_level = self.model.config['mft_system']['mft_agg_deposit_level']
        self.mft_interest_rate = self.model.config['mft_system']['interest_rate']
        self.mft_withdrawal_rate = self.model.config['mft_system']['withdrawal_rate']
        self.mean_withdrawal_rate = self.model.compute_mean_withdrawal_rate()
        self.mean_field_name = 'MFT' + str(DepositorType) + '_mean_withdrawal_rate'

        # self.mean_field_name = 'MFT' + str(number) + '_mean_withdrawal_rate'
        # self.model.datacollector.model_vars[self.mean_field_name] = self.mean_withdrawal_rate
        logger.info(f"MFT {self.mean_field_name} created. Mean withdrawal rate: {self.mean_withdrawal_rate}.")

    
        

