from mesa import Agent
from agents.bank_agent import Bank
from enum import Enum
import random
import logging


logger = logging.getLogger(__name__)

class BDI:
    def __init__(self, config, depositor):
        self.depositor = depositor
        self.beliefs = {
            'interest_rates': config['exogenous']['interest_rate_dynamic_10'], # pull interest rates from config 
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


class Depositor(Agent):
    def __init__(self, unique_id: int, model): #, risk_aversion: float
        super().__init__(unique_id, model)
        self.initial_balance = 100
        self.balance = 0
        self.income = 2000
        self.bank = None
        self.owns_account = False
        self.depositor_exit = False
        self.current_deposit_amount = 0
        self.set_up_bdi()

        # self.current_withdraw_amount = 0
        # self.risk_aversion = risk_aversion
        # self.bdi.update_desires(risk_aversion)

    def set_up_bdi(self):
        self.bdi = BDI(config=self.model.config, depositor=self)

    def decide_period_actions(self):
        # Update beliefs based on current market conditions
        self.update_bdi_beliefs_single_bank()
        # self.current_deposit_amount = self.bdi.intentions['deposit_amount'] 
        # self.current_withdraw_amount = self.bdi.intentions['withdraw_amount']
        
        # Get action from BDI module
        intentions = self.bdi.get_action()
        logger.info(f"Depositor {self.unique_id} intentions: {intentions}")

        # Execute actions based on intentions
        if intentions['withdraw_amount'] > 0:
            self.withdraw(intentions['withdraw_amount'])
            logger.info(f"Depositor {self.unique_id} withdrew {intentions['withdraw_amount']}")
        elif intentions['deposit_amount'] > 0:
            self.deposit(intentions['deposit_amount'])
            logger.info(f"Depositor {self.unique_id} deposited {intentions['deposit_amount']}")
        else:
            logger.info(f"Depositor {self.unique_id} has no intentions")

        logger.info(f"Depositor {self.unique_id} period actions decided.")

    def update_bdi_beliefs_single_bank(self):
        new_beliefs = {
            # 'interest_rates': {bank.unique_id: bank.interest_rate for bank in self.model.schedule.agents if isinstance(bank, Bank)},
            # 'market_stability': self.model.get_market_stability() # linked to loan existence.
            'interest_rate': self.model.bank.interest_rate_horizon[self.model.current_period]
        }
        self.bdi.update_beliefs(new_beliefs)
        logger.info(f"Depositor {self.unique_id} beliefs updated: {self.bdi.beliefs}")


    # def update_bdi_beliefs_multiple(self):
    #     new_beliefs = {
    #         'bank_safety': {bank.unique_id: bank.get_safety_score() for bank in self.model.schedule.agents if isinstance(bank, Bank)},
    #         'interest_rates': {bank.unique_id: bank.interest_rate for bank in self.model.schedule.agents if isinstance(bank, Bank)},
    #         # 'market_stability': self.model.get_market_stability() # linked to loan existence.
    #     }
    #     self.bdi.update_beliefs(new_beliefs)
    #     logger.info(f"Depositor {self.unique_id} beliefs updated: {self.bdi.beliefs}")

    # def change_bank(self, new_bank_id):
    #     new_bank = next((bank for bank in self.model.schedule.agents if isinstance(bank, Bank) and bank.unique_id == new_bank_id), None)
    #     if new_bank:
    #         if self.bank:
    #             self.bank.deposits -= self.balance
    #             self.bank.reserves -= self.balance
    #         self.bank = new_bank
    #         self.bank.deposits += self.balance
    #         self.bank.reserves += self.balance
    #         self.owns_account = True
    #     else:
    #         self.bank = None
    #         self.owns_account = False

    def withdraw(self, amount):
        if self.bank and self.balance >= amount:
            self.balance -= amount
            self.bank.deposits -= amount
            self.bank.reserves -= amount
            if self.balance == 0:
                self.owns_account = False
                self.bank = None

    def deposit(self, amount):
        self.current_deposit_amount = amount
        if self.bank:
            self.balance += amount
            self.bank.deposits += amount
            # self.bank.reserves += amount

    # def find_bank(self):
    #     intentions = self.bdi.get_action()
    #     self.change_bank(intentions['current_bank'])

    def end_period_actions(self):
        self.current_deposit_amount = 0

    def step(self):
        if not self.depositor_exit:
            logger.info(f"Depositor {self.unique_id} balance: {self.balance}")
            logger.info(f"Depositor {self.unique_id} current deposit amount: {self.current_deposit_amount}")
            self.decide_period_actions()
            # self.end_period_actions()



class DepositorRiskAversionType(Enum):
    RISK_AVERSE = 1
    RISK_NEUTRAL = 2
    RISK_LOVING = 3



# class BDI_multiple_banks:
#     def __init__(self, config):
#         self.beliefs = {
#             'bank_safety': {},  # Perceived safety of each bank
#             # 'interest_rates': {},  # Known interest rates for each bank
#             'interest_rates': config['exogenous']['interest_rate_dynamic_10'], # pull interest rates from config 
#             'market_stability': 1.0,  # Overall market stability (0.0 to 1.0)
#         }
#         self.desires = {
#             'maximize_returns': 0.5,  # Desire to maximize returns (0.0 to 1.0)
#             'minimize_risk': 0.5,  # Desire to minimize risk (0.0 to 1.0)
#         }
#         self.intentions = {
#             'current_bank': None,  # The bank the agent intends to use
#             'withdraw_amount': 0,  # Amount the agent intends to withdraw
#             'deposit_amount': 0,  # Amount the agent intends to deposit
#         }
#         logger.info(f"BDI initialized with beliefs: {self.beliefs}, desires: {self.desires}, intentions: {self.intentions}")

#     def update_beliefs(self, new_beliefs: dict):
#         for key, value in new_beliefs.items():
#             if key in self.beliefs:
#                 self.beliefs[key] = value

#     def update_desires(self, risk_aversion: float):
#         # Adjust desires based on risk aversion
#         self.desires['maximize_returns'] = 1 - risk_aversion
#         self.desires['minimize_risk'] = risk_aversion


#     def form_intentions_multiple_banks(self):   # Logic to form intentions based on beliefs and desires
#         if self.model.banks == 1:
#             interest_rate = self.beliefs['interest_rates'][self.model.current_period]

#         else:
#             # safest_bank = max(self.beliefs['bank_safety'], key=self.beliefs['bank_safety'].get)
#             # highest_interest = max(self.beliefs['interest_rates'], key=self.beliefs['interest_rates'].get)

#             # interest_rate = self.beliefs['interest_rates'][self.model.schedule.time]
            

#         if self.desires['minimize_risk'] > self.desires['maximize_returns']:
#             self.intentions['current_bank'] = safest_bank
#         else:
#             self.intentions['current_bank'] = highest_interest

#         # Determine withdraw/deposit amounts based on market stability
#         if self.beliefs['market_stability'] < 0.5:
#             self.intentions['withdraw_amount'] = 50  # Example amount
#         else:
#             self.intentions['deposit_amount'] = 20  # Example amount

#     def get_action(self):
#         self.form_intentions()
#         return self.intentions

