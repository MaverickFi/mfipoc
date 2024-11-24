import random
from utils.constants import *

class BaseInterestRateMechanism:
    def __init__(self, periods: int):
        self.interest_rates = self.setup_interest_rate(periods)
    
    def setup_interest_rate(self, periods: int):
        # This should be a vector of length equal to the number of periods in simulation.
        rates = [INTEREST_RATE_REGIME_MEAN_1 for _ in range(periods)]
        # interest_rate_dynamic_10 = config['exogenous']['interest_rate_dynamic_10']
        # TODO replace with data from API call 
        return rates
    
    # def update_interest_rate(self):
    #     # This should be a function that updates the interest rate based on the state of the model
    #     pass

class RiskFreeRateMechanism(BaseInterestRateMechanism):
    def __init__(self, periods: int):
        super().__init__(periods)

    # def update_interest_rate(self):
    #     pass


class BankInterestRateMechanism(BaseInterestRateMechanism):
    def __init__(self, periods: int):
        super().__init__(periods)

    # def update_interest_rate(self):
    #     pass