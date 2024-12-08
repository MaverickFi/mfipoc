from collections import OrderedDict
import numpy as np
from random import choice, shuffle, choices
from mesa import Agent
import logging
from utils.constants import *
from agent_resources.account import Account
logger = logging.getLogger(__name__)


class Bank(Agent):
    def __init__(self, unique_id, model):
        super().__init__(unique_id, model)
        self.initial_equity = BASE_BANK_EQUITY
        self.equity = BASE_BANK_EQUITY
        self.deposits = 0
        self.depositors = []
        self.loans = 0
        self.reserves = self.equity + self.deposits
        self.defaulted_loans = 0
        self.min_reserves_ratio = BASE_BANK_MIN_RESERVES_RATIO
        self.capital_ratio = BASE_BANK_CAPITAL_RATIO
        self.solvent = True
        self.bankrupted = False
        self.savings_accounts = []
        self.money_market_accounts = []

        # TODO RiskFreeRate IR Mechanism for whole model and individual IRMs for each bank.
        # TODO: Interest Rate Horizon?
        # self.interest_rate = self.model.interest_rate_mechanism.interest_rate  
        # self.interest_rate = None
        
        self.period_number = self.model.current_period
        self.interest_rate_horizon = self.setup_bank_interest_rates()
        self.current_interest_rate = self.current_interest_rate()
        self.savings_accounts_interest_rate = None
        self.money_market_accounts_interest_rate = None


        self.base_interest_rate = self.model.config['exogenous']['interest_rate_static']
        self.base_deposit_level = self.model.config['bank_agent']['deposit_level']

        # self.loan_book = []
        
        # self.risk_appetite = None
        # self.market_share_goals = None
        # self.customer_retention_goals = None
        # self.profit_margin_deposit = None
        # self.operating_costs = None
        # self.branch_network_size = None
        # self.digital_banking_capabilities = None
        # self.brand_strength = None

    def __str__(self) -> str:
        return f"Bank {self.unique_id}"
    
    def __repr__(self) -> str:
        return f"Bank {self.unique_id}" 

    def setup_bank_interest_rates(self) -> list:
        # self.interest_rate = self.model.risk_free_rate_mechanism.interest_rates[self.period_number]
        rates = self.model.risk_free_rate_mechanism.interest_rates
        return rates
    
    def current_interest_rate(self) -> float:
        return self.interest_rate_horizon[self.model.current_period]

    def initialize_accounts(self) -> None:
        for depositor in self.depositors:
            self.savings_accounts.append(Account('savings', depositor.unique_id, 0))
            self.money_market_accounts.append(Account('money_market', depositor.unique_id, 0))
            logger.info(f"Bank {self.unique_id} initialized accounts for depositor {depositor.unique_id}.")

    def calculate_period_bank_deposits_savings(self) -> float:
        total_savings_deposits = 0
        for account in self.savings_accounts:
            total_savings_deposits += account.balance
        return total_savings_deposits
    
    def calculate_period_bank_deposits_money_market(self) -> float:
        total_money_market_deposits = 0
        for account in self.money_market_accounts:
            total_money_market_deposits += account.balance
        return total_money_market_deposits

    def update_reserves(self) -> None:
        savings_deposits = self.calculate_period_bank_deposits_savings()
        money_market_deposits = self.calculate_period_bank_deposits_money_market()
        self.reserves = self.equity + savings_deposits + money_market_deposits
        logger.info(f"Bank {self.unique_id} has reserves of {self.reserves}.")
    
    def step(self) -> None:
        if self.solvent:
            # self.evaluate_solvency()
            # self.evaluate_liquidity()
            # self.make_loans() # TODO:loans not done,
            # self.pay_dividends()

            self.update_reserves()

            logger.info(f"Bank {self.unique_id} is solvent.")
            logger.info(f"Bank {self.unique_id} has reserves of {self.reserves}.")
        else:
            self.handle_bankruptcy()

    # unused L1
    def evaluate_liquidity(self) -> None:
        reserves_ratio = self.reserves / (self.deposits + 1)  # Avoid divide by zero
        if reserves_ratio < self.min_reserves_ratio:
            # Try to raise reserves, else face liquidity issues
            self.raise_reserves()
    
    # unused L2
    def raise_reserves(self) -> None:
        # Borrow from other banks or sell assets to raise liquidity
        logger.info(f"Bank {self.unique_id} is raising reserves.")
        if self.reserves < 0:
            self.bankrupted = True

    # unused L1
    def evaluate_solvency(self) -> None:
        total_assets = self.reserves + self.loans
        risk_weighted_assets = self.loans * BANK_RISK_WEIGHTED_ASSETS_MULTIPLIER  # Assume some risk weighting for simplicity
        capital_ratio = self.equity / risk_weighted_assets if risk_weighted_assets > 0 else 0
        
        if capital_ratio < self.capital_ratio:
            self.solvent = False
            logging.info(f"Bank {self.unique_id} is insolvent with capital ratio {capital_ratio}.")
    

    
    # def setup_interest_rate(self):
    #     # This should be a vector of length equal to the number of periods in simulation.
    #     config = self.model.config
    #     interest_rate_dynamic_10 = config['exogenous']['interest_rate_dynamic_10']
    #     # TODO: replace with interest rate from IR model
    #     return interest_rate_dynamic_10

    # not done; L3
    # def make_loans(self):
    #     if self.model.loans:
    #     # Decide to approve loans based on liquidity and capital
    #         available_loans = [loan for loan in self.loans if not loan.approved]
    #         if available_loans:
    #             for loan in available_loans:
    #                 if self.approve_loan(loan):
    #                 self.loan_book.append(loan)
    #                 loan.approved = True
    #                 self.loans += loan.amount
    #                 self.reserves -= loan.amount  # Loaning reduces reserves
    #                 logger.info(f"Bank {self.unique_id} approved loan of {loan.amount}.")

    # unused L3
    def approve_loan(self, loan) -> bool:
        # Simple condition to approve a loan
        if self.reserves > 10 and self.solvent:
            return True
        return False
    
    # unused L3
    def pay_dividends(self) -> None:
        # Pay dividends if bank has excess equity
        if self.equity > 150:
            dividend = self.equity - 150
            self.equity -= dividend
            logger.info(f"Bank {self.unique_id} paid dividend of {dividend}.")
    
    # unused L2
    def handle_bankruptcy(self) -> None:
        if self.bankrupted:
            logger.info(f"Bank {self.unique_id} has gone bankrupt!")
            # Liquidate the bank and recover deposits or default loans
            self.liquidate()

    # unused L2
    def liquidate(self) -> None:
        # Handle liquidation logic
        logger.info(f"Bank {self.unique_id} is liquidating its assets.")
        self.loan_book.clear()
        self.deposits = 0
        self.loans = 0
        self.equity = 0
        self.reserves = 0
        self.bankrupted = True

    # unused L2
    def get_safety_score(self) -> float:
        # Calculate safety score based on reserves, deposits, and loans
        total_assets = self.reserves + self.loans
        risk_weighted_assets = self.loans * 0.5  # Assume some risk weighting for simplicity
        capital_ratio = self.equity / risk_weighted_assets if risk_weighted_assets > 0 else 0
        return capital_ratio
    
    # unused L3
    def calculate_total_assets(self) -> float:
        self.total_assets = self.bank_reserves + self.bank_loans

    # unused L2
    def calculate_leverage_ratio(self) -> float:
        self.leverage_ratio = self.equity / self.total_assets if self.total_assets !=0 else 0

    # unused L3
    def calculate_capital_ratio(self) -> float:
        self.capital_ratio = self.equity / self.rwassets if self.rwassets !=0 else 0

    # unused L3
    def calculate_reserve_ratio(self) -> float:
        self.reserves_ratio = self.bank_reserves / self.bank_deposits if self.bank_deposits !=0 else 0

    # unused L3
    def calculate_reserve(self) -> None:
        self.bank_reserves = self.bank_reserves + self.net_deposit_flow


class FTPMechanism:
    def __init__(self, bank):
        self.bank = bank
        self.loan_book = bank.loan_book
        self.business_costs_lending = bank.business_costs_lending
        self.business_costs_deposit = bank.business_costs_deposit
        # self.loan_loss_rate = bank.loan_loss_rate
        self.target_return_on_assets = bank.target_return_on_assets
        # strategic goals 
        # competitor behaviour assessment 
        # market conditions

        self.lending_rate = self.business_costs_lending + self.target_return_on_assets
        self.deposit_rate = self.business_costs_deposit + self.target_return_on_assets

    def get_FTP_rate(self):
        return self.FTP_rate
    
    