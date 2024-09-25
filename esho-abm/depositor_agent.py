from mesa import Agent
from bank_agent import Bank
from enum import Enum
import logging
# class DepositorType(Enum):
#     RISK_AVERSE = 1
#     RISK_NEUTRAL = 2
#     RISK_LOVING = 3

class BDI:
    def __init__(self):
        self.beliefs = {
            'bank_safety': {},  # Perceived safety of each bank
            'interest_rates': {},  # Known interest rates for each bank
            'market_stability': 1.0,  # Overall market stability (0.0 to 1.0)
        }
        self.desires = {
            'maximize_returns': 0.5,  # Desire to maximize returns (0.0 to 1.0)
            'minimize_risk': 0.5,  # Desire to minimize risk (0.0 to 1.0)
        }
        self.intentions = {
            'current_bank': None,  # The bank the agent intends to use
            'withdraw_amount': 0,  # Amount the agent intends to withdraw
            'deposit_amount': 0,  # Amount the agent intends to deposit
        }
        logger.info(f"BDI initialized with beliefs: {self.beliefs}, desires: {self.desires}, intentions: {self.intentions}")

    def update_beliefs(self, new_beliefs: dict):
        for key, value in new_beliefs.items():
            if key in self.beliefs:
                self.beliefs[key] = value

    def update_desires(self, risk_aversion: float):
        # Adjust desires based on risk aversion
        self.desires['maximize_returns'] = 1 - risk_aversion
        self.desires['minimize_risk'] = risk_aversion

    def form_intentions(self):
        # Logic to form intentions based on beliefs and desires
        safest_bank = max(self.beliefs['bank_safety'], key=self.beliefs['bank_safety'].get)
        highest_interest = max(self.beliefs['interest_rates'], key=self.beliefs['interest_rates'].get)

        if self.desires['minimize_risk'] > self.desires['maximize_returns']:
            self.intentions['current_bank'] = safest_bank
        else:
            self.intentions['current_bank'] = highest_interest

        # Determine withdraw/deposit amounts based on market stability
        if self.beliefs['market_stability'] < 0.5:
            self.intentions['withdraw_amount'] = 50  # Example amount
        else:
            self.intentions['deposit_amount'] = 20  # Example amount

    def get_action(self):
        self.form_intentions()
        return self.intentions

class Depositor(Agent):
    def __init__(self, unique_id: int, model): #, risk_aversion: float
        super().__init__(unique_id, model)
        self.balance = 100
        self.bank = None
        self.owns_account = False
        self.depositor_exit = False
        self.bdi = BDI()
        # self.risk_aversion = risk_aversion
        # self.bdi.update_desires(risk_aversion)

    def decide_period_actions(self):
        # Update beliefs based on current market conditions
        self.update_bdi_beliefs()
        
        # Get action from BDI module
        intentions = self.bdi.get_action()
        
        # Execute actions based on intentions
        if intentions['current_bank'] != self.bank:
            self.change_bank(intentions['current_bank'])
        
        if intentions['withdraw_amount'] > 0:
            self.withdraw(intentions['withdraw_amount'])
        elif intentions['deposit_amount'] > 0:
            self.deposit(intentions['deposit_amount'])

    def update_bdi_beliefs(self):
        new_beliefs = {
            'bank_safety': {bank.unique_id: bank.get_safety_score() for bank in self.model.schedule.agents if isinstance(bank, Bank)},
            'interest_rates': {bank.unique_id: bank.interest_rate for bank in self.model.schedule.agents if isinstance(bank, Bank)},
            'market_stability': self.model.get_market_stability()
        }
        self.bdi.update_beliefs(new_beliefs)

    def change_bank(self, new_bank_id):
        new_bank = next((bank for bank in self.model.schedule.agents if isinstance(bank, Bank) and bank.unique_id == new_bank_id), None)
        if new_bank:
            if self.bank:
                self.bank.deposits -= self.balance
                self.bank.reserves -= self.balance
            self.bank = new_bank
            self.bank.deposits += self.balance
            self.bank.reserves += self.balance
            self.owns_account = True
        else:
            self.bank = None
            self.owns_account = False

    def withdraw(self, amount):
        if self.bank and self.balance >= amount:
            self.balance -= amount
            self.bank.deposits -= amount
            self.bank.reserves -= amount
            if self.balance == 0:
                self.owns_account = False
                self.bank = None

    def deposit(self, amount):
        if self.bank:
            self.balance += amount
            self.bank.deposits += amount
            self.bank.reserves += amount
        else:
            self.find_bank()
            if self.bank:
                self.deposit(amount)

    def find_bank(self):
        intentions = self.bdi.get_action()
        self.change_bank(intentions['current_bank'])

    def step(self):
        if not self.depositor_exit:
            self.decide_period_actions()