"""
Deprecated: BDI agents are not used in the current implementation of the model.

"""

class BDI:
    def __init__(self, config, depositor):
        self.depositor = depositor
        self.beliefs = {
            # 'interest_rates': config['exogenous']['interest_rate_dynamic_10'], # pull interest rates from config 
            'interest_rates': self.depositor.bank.current_interest_rate, # pull interest rate from assigned bank
            'market_stability': 1.0,  # Overall market stability (0.0 to 1.0)
        }
        self.desires = {
            'maximize_returns': 0.5,  # Desire to maximize returns (0.0 to 1.0)
            'minimize_risk': 0.5,  # Desire to minimize risk (0.0 to 1.0)
        }
        self.intentions = {
            'withdraw_amount': 0,  # Amount the agent intends to withdraw
            'deposit_amount': 0,  # Amount the agent intends to deposit
        }
        logger.info(f"Depositor {depositor.unique_id} using BDI (single bank) initialized with beliefs: {self.beliefs}, desires: {self.desires}, intentions: {self.intentions}")

    def update_beliefs(self, new_beliefs: dict):
        for key, value in new_beliefs.items():
            if key in self.beliefs:
                self.beliefs[key] = value

    def update_desires(self, risk_aversion: float):
        # Adjust desires based on risk aversion
        self.desires['maximize_returns'] = 1 - risk_aversion
        self.desires['minimize_risk'] = risk_aversion

    def form_intentions(self):
        # form intentions based on beliefs and desires
        # interest_rate = self.beliefs['interest_rates'][self.model.current_period]

        # # if self.desires['minimize_risk'] > self.desires['maximize_returns']:
        # #     self.intentions['current_bank'] = 

        # # Determine withdraw/deposit amounts based on interest rate
        if self.beliefs['interest_rates'][self.depositor.model.current_period] > 0.02:
            self.intentions['deposit_amount'] = 20
        else:
            self.intentions['withdraw_amount'] = 20

    def get_action(self):
        self.form_intentions()
        return self.intentions
    


class BDI_multiple:
    def __init__(self, config, depositor):
        self.depositor = depositor
        self.beliefs = {
            # 'interest_rates': config['exogenous']['interest_rate_dynamic_10'], # pull interest rates from config 
            'interest_rates': self.depositor.bank.current_interest_rate, # pull interest rate from assigned bank
            'market_stability': 1.0,  # Overall market stability (0.0 to 1.0)
        }
        self.desires = {
            'maximize_returns': 0.5,  # Desire to maximize returns (0.0 to 1.0)
            'minimize_risk': 0.5,  # Desire to minimize risk (0.0 to 1.0)
        }
        self.intentions = {
            'withdraw_amount': 0,  # Amount the agent intends to withdraw
            'deposit_amount': 0,  # Amount the agent intends to deposit
        }
        logger.info(f"Depositor {depositor.unique_id} using BDI (single bank) initialized with beliefs: {self.beliefs}, desires: {self.desires}, intentions: {self.intentions}")

    def update_beliefs(self, new_beliefs: dict):
        for key, value in new_beliefs.items():
            if key in self.beliefs:
                self.beliefs[key] = value

    def update_desires(self, risk_aversion: float):
        # Adjust desires based on risk aversion
        self.desires['maximize_returns'] = 1 - risk_aversion
        self.desires['minimize_risk'] = risk_aversion

    def form_intentions(self):
        # form intentions based on beliefs and desires
        # interest_rate = self.beliefs['interest_rates'][self.model.current_period]

        # # if self.desires['minimize_risk'] > self.desires['maximize_returns']:
        # #     self.intentions['current_bank'] = 

        # # Determine withdraw/deposit amounts based on interest rate
        if self.beliefs['interest_rates'][self.depositor.model.current_period] > 0.02:
            self.intentions['deposit_amount'] = 20
        else:
            self.intentions['withdraw_amount'] = 20

    def get_action(self):
        self.form_intentions()
        return self.intentions