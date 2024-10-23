from mesa import Agent
from agents.bank_agent import Bank
from enum import Enum
import random
import logging
import numpy as np

from utils.constants import *

logger = logging.getLogger(__name__)



class DepositorRiskAversionType(Enum):
    RISK_AVERSE = 1
    RISK_NEUTRAL = 2
    RISK_LOVING = 3



class DepositorCSV(Agent):
    def __init__(
            self, unique_id: int, 
            model, 
            depositor_raw_data,
            ):
        super().__init__(unique_id, model)
        self.depositor_raw_data = depositor_raw_data
        self.initial_balance = self.depositor_raw_data['balance']
        self.balance = self.initial_balance
        self.age = self.depositor_raw_data['age']
        self.income = DEPOSITOR_INCOME_DICT[self.depositor_raw_data['job']]
        self.gender = random.choice(['male', 'female'])
        self.marital = self.depositor_raw_data['marital']
        self.education = self.depositor_raw_data['education']
        self.housing = self.depositor_raw_data['housing']
        self.loan = self.depositor_raw_data['loan']
        self.default = self.depositor_raw_data['default']
        self.duration = self.depositor_raw_data['duration']
        self.financial_literacy = self.infer_financial_literacy(self.age, self.gender, self.income, self.education)
        self.advisory_use = self.infer_financial_advisory_use(self.age, self.income, self.education)
        self.bank = None
        self.owns_account = False
        self.depositor_exit = False
        self.current_deposit_amount = 0
        self.risk_aversion = random.choice(list(DepositorRiskAversionType))
        self.current_withdraw_amount = 0
        
        self.average_deposit_amount = self.set_up_average_deposit_amount()
        self.withdrawal_probability = 0.5
        # self.set_up_bdi()
        
        logger.info(f"Depositor {self.unique_id} initialized with age: {self.age}, income: {self.income}, education: {self.education}, gender: {self.gender}, marital: {self.marital}, housing: {self.housing}, loan: {self.loan}, duration: {self.duration}, default: {self.default}, balance: {self.balance}.")
        logger.info(f"Depositor {self.unique_id} initialized with financial literacy: {self.financial_literacy}, advisory use: {self.advisory_use}, risk aversion: {self.risk_aversion}")
        # TODO dataclass attributes for type/config input. Values for 
        
        # self.bdi.update_desires(risk_aversion)

    def set_up_bdi(self):
        if self.model.num_banks == 1:
            self.bdi = BDI(config=self.model.config, depositor=self)
        else:
            self.bdi = BDI_multiple(config=self.model.config, depositor=self)
        logger.info(f"Depositor {self.unique_id} BDI initialized. Type: {type(self.bdi)}")
        logger.info(f"Depositor {self.unique_id} BDI beliefs: {self.bdi.beliefs}")

    def infer_financial_literacy(age: int, gender: str, income: float, education: str) -> float:
        # Normalize age factor (younger people might score lower in financial literacy)
        age_factor = (age / 100) if age <= 100 else 1.0
        # Gender factor (based on trends, could be used as a modifier)
        gender_factor = DEPOSITOR_FINANCIAL_LITERACY_MALE_FACTOR if gender.lower() == 'male' else DEPOSITOR_FINANCIAL_LITERACY_FEMALE_FACTOR
        # Normalize income factor (higher income could correlate with higher financial literacy)
        income_factor = np.log1p(income) / 10  # Normalizing income using log function
        # Education factor based on assumed level of financial literacy associated with each level
        education_map = {
            'secondary': 0.5,
            'tertiary': 0.7,
            'other': 0.8,
        }
        education_factor = education_map.get(education.lower(), 0.4)  # Default for less than secondary school
        
        # Combine factors with some weightings
        raw_score = (DEPOSITOR_FINANCIAL_LITERACY_AGE_WEIGHT * age_factor) + (DEPOSITOR_FINANCIAL_LITERACY_GENDER_WEIGHT * gender_factor) + (DEPOSITOR_FINANCIAL_LITERACY_INCOME_WEIGHT * income_factor) + (DEPOSITOR_FINANCIAL_LITERACY_EDUCATION_WEIGHT * education_factor)
        
        # Clamp the result in range 0.01 to 0.99
        financial_literacy_score = max(0.01, min(0.99, raw_score))
        
        return round(financial_literacy_score, 2)


    def infer_financial_advisory_use(age: int, income: float, education: str) -> float:
        # Age factor (middle-aged and retired individuals are more likely to use financial advisory)
        if age < 30:
            age_factor = 0.3
        elif 30 <= age < 50:
            age_factor = 0.7
        else:  # 50 and above
            age_factor = 0.9
        
        # Income factor (high-income earners are more likely to use financial advisory)
        income_factor = np.log1p(income) / 10  # Normalize income similarly using log function
        
        # Education factor (higher education levels are more likely to use financial advisory)
        education_map = {
            'secondary': 0.5,
            'tertiary': 0.7,
            'other': 0.8,
        }
        education_factor = education_map.get(education.lower(), 0.3)  # Default for less than high school
        
        # Combine factors with weightings that align with typical financial advisory usage patterns
        raw_score = (DEPOSITOR_FINANCIAL_ADVISORY_USE_AGE_WEIGHT * age_factor) + (DEPOSITOR_FINANCIAL_ADVISORY_USE_INCOME_WEIGHT * income_factor) + (DEPOSITOR_FINANCIAL_ADVISORY_USE_EDUCATION_WEIGHT * education_factor)
        
        # Clamp the result in range 0.01 to 0.99
        advisory_use_score = max(0.01, min(0.99, raw_score))
        
        return round(advisory_use_score, 2)

    def set_up_average_deposit_amount(self) -> float:
        mean = self.income * 0.1
        std_dev = mean * 0.2
        average_deposit = random.normalvariate(mean, std_dev)
        logger.info(f"Depositor {self.unique_id} average deposit amount set to {average_deposit}")
        return average_deposit


    def mfi_decide_deposit_amount(self) -> float:
        deposit = self.average_deposit_amount
        logger.info(f"Depositor {self.unique_id} deposit amount: {deposit}")
        return deposit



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

    # def end_period_actions(self):
    #     self.current_deposit_amount = 0

    def mfi_decide_withdrawal_amount(self):
        # The agent's withdrawal decision is influenced by the mean withdrawal rate
        if self.withdrawal_probability < self.model.mean_withdrawal_rate:
            # Withdraw some percentage of their deposit
            logger.info(f"Depositor {self.unique_id} withdrawal probability: {self.withdrawal_probability}, mean withdrawal rate: {self.model.mean_withdrawal_rate}")
            withdrawal_amount = self.deposit_amount * 0.1  # 10% withdrawal
            self.deposit_amount -= withdrawal_amount
            logger.info(f"Depositor {self.unique_id} withdrew {withdrawal_amount}. Deposit amount: {self.deposit_amount}.")
            return withdrawal_amount
        else:
            logger.info(f"Depositor {self.unique_id} no withdrawal.")
            return 0  # No withdrawal

    def mfi_decide_period_actions(self):
        deposit_amount = self.mfi_decide_deposit_amount()
        withdrawal_amount = self.mfi_decide_withdrawal_amount() 
        if withdrawal_amount > 0:
            self.withdraw(withdrawal_amount)
            logger.info(f"Depositor {self.unique_id} withdrew {withdrawal_amount}")
        
        if deposit_amount > 0:
            self.deposit(deposit_amount)
            logger.info(f"Depositor {self.unique_id} deposited {deposit_amount}")
        

    def decide_period_actions(self):
        # Update beliefs based on current market conditions
        if self.model.num_banks == 1:
            self.update_bdi_beliefs_single_bank()
        else:
            self.update_bdi_beliefs_multiple()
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



    def update_bdi_beliefs_multiple(self):
        new_beliefs = {
            'bank_safety': {bank.unique_id: bank.get_safety_score() for bank in self.model.schedule.agents if isinstance(bank, Bank)},
            'interest_rates': {bank.unique_id: bank.current_interest_rate for bank in self.model.schedule.agents if isinstance(bank, Bank)},
            # 'market_stability': self.model.get_market_stability() # linked to loan existence.
        }
        self.bdi.update_beliefs(new_beliefs)
        logger.info(f"Depositor {self.unique_id} beliefs updated: {self.bdi.beliefs}")


    
    def step(self):
        if not self.depositor_exit:
            logger.info(f"Depositor {self.unique_id} deciding period actions.")
            logger.info(f"Depositor {self.unique_id} balance: {self.balance}")
            logger.info(f"Depositor {self.unique_id} current deposit amount: {self.current_deposit_amount}")
            # self.decide_period_actions() # old - BDI
            # self.end_period_actions()
            # self.mfi_decide_withdrawal_amount
            self.mfi_decide_period_actions()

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
    


class DepositorRiskAversionType(Enum):
    RISK_AVERSE = 1
    RISK_NEUTRAL = 2
    RISK_LOVING = 3
