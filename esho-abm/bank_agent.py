from collections import OrderedDict
import numpy as np
from random import choice, shuffle, choices
from mesa import Agent

class Bank(Agent):
    def __init__(self, unique_id, model):
        super().__init__(unique_id, model)
        self.equity = 100
        self.deposits = 0
        self.loans = 0
        self.reserves = 0
        self.defaulted_loans = 0
        self.min_reserves_ratio = 0.03
        self.capital_ratio = 0.08
        self.loan_book = []
        self.solvent = True
        self.bankrupted = False
        self.interest_rate = self.model.interest_rate_mechanism.interest_rate   
        # self.interest_rate = self.setup_interest_rate() # This should be a vector of 52 numbers. 
        self.period_number = 0
    
    # def setup_interest_rate(self):
    #     # This should be a vector of 52 numbers
    #     return 0.05
    
    def step(self):
        if self.solvent:
            self.evaluate_solvency()
            self.evaluate_liquidity()
            self.make_loans()
            self.pay_dividends()
        else:
            self.handle_bankruptcy()

    def evaluate_liquidity(self):
        reserves_ratio = self.reserves / (self.deposits + 1)  # Avoid divide by zero
        if reserves_ratio < self.min_reserves_ratio:
            # Try to raise reserves, else face liquidity issues
            self.raise_reserves()
    
    def raise_reserves(self):
        # Borrow from other banks or sell assets to raise liquidity
        print(f"Bank {self.unique_id} is raising reserves.")
        if self.reserves < 0:
            self.bankrupted = True

    def evaluate_solvency(self):
        total_assets = self.reserves + self.loans
        risk_weighted_assets = self.loans * 0.5  # Assume some risk weighting for simplicity
        capital_ratio = self.equity / risk_weighted_assets if risk_weighted_assets > 0 else 0
        
        if capital_ratio < self.capital_ratio:
            self.solvent = False
            print(f"Bank {self.unique_id} is insolvent with capital ratio {capital_ratio}.")
    
    def make_loans(self):
        # Decide to approve loans based on liquidity and capital
        available_loans = [loan for loan in self.model.loans if not loan.approved]
        if available_loans:
            for loan in available_loans:
                if self.approve_loan(loan):
                    self.loan_book.append(loan)
                    loan.approved = True
                    self.loans += loan.amount
                    self.reserves -= loan.amount  # Loaning reduces reserves
                    print(f"Bank {self.unique_id} approved loan of {loan.amount}.")

    def approve_loan(self, loan):
        # Simple condition to approve a loan
        if self.reserves > 10 and self.solvent:
            return True
        return False
    
    def pay_dividends(self):
        # Pay dividends if bank has excess equity
        if self.equity > 150:
            dividend = self.equity - 150
            self.equity -= dividend
            print(f"Bank {self.unique_id} paid dividend of {dividend}.")
    
    def handle_bankruptcy(self):
        if self.bankrupted:
            print(f"Bank {self.unique_id} has gone bankrupt!")
            # Liquidate the bank and recover deposits or default loans
            self.liquidate()

    def liquidate(self):
        # Handle liquidation logic
        print(f"Bank {self.unique_id} is liquidating its assets.")
        self.loan_book.clear()
        self.deposits = 0
        self.loans = 0
        self.equity = 0
        self.reserves = 0

    def get_safety_score(self):
        # Calculate safety score based on reserves, deposits, and loans
        total_assets = self.reserves + self.loans
        risk_weighted_assets = self.loans * 0.5  # Assume some risk weighting for simplicity
        capital_ratio = self.equity / risk_weighted_assets if risk_weighted_assets > 0 else 0
        return capital_ratio
    
