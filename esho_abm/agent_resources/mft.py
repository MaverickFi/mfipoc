import logging
import toml
from utils.constants import MFT_DEFINITION


# config = toml.load('/root/projects/depositai/esho/esho_abm/config.toml')

# import config.toml from run.py
# from run import config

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
        self.mft_type = DepositorType #value
        self.plain_mft_type = str(DepositorType).split(':')[0]
        self.plain_mft_type = str(self.plain_mft_type).split('.')[1].upper()
        logger.info(self.plain_mft_type)
        self.base_interest_rate = MFT_DEFINITION[self.plain_mft_type]['mft_interest_rate']
        self.base_deposit_level = MFT_DEFINITION[self.plain_mft_type]['mft_deposit_level']
        self.mft_deposit_level = MFT_DEFINITION[self.plain_mft_type]['mft_deposit_level']
        self.mft_interest_rate = self.model.config['mft_system']['interest_rate']
        self.mft_withdrawal_rate = MFT_DEFINITION[self.plain_mft_type]['mft_withdrawal_rate']
        self.mean_withdrawal_rate = self.model.compute_mean_withdrawal_rate()
        self.mean_field_name = 'MFT' + self.plain_mft_type + '_mean_withdrawal_rate'

        # self.mean_field_name = 'MFT' + str(number) + '_mean_withdrawal_rate'
        # self.model.datacollector.model_vars[self.mean_field_name] = self.mean_withdrawal_rate
        logger.info(f"MFT {self.mean_field_name} created. Mean withdrawal rate: {self.mean_withdrawal_rate}.")
    
    def __str__(self):
        return str(self.mft_type)

    # def update(self):
    #     """
    #     Update the MFT object.
    #     """
    #     self.mean_withdrawal_rate = self.model.compute_mean_withdrawal_rate()
    #     self.model.datacollector.model_vars[self.mean_field_name] = self.mean_withdrawal_rate
    #     logger.info(f"MFT {self.mean_field_name} updated. Mean withdrawal rate: {self.mean_withdrawal_rate}.")
    

