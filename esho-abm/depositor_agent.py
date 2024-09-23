from mesa import Agent, Model
from mesa.time import RandomActivation
from mesa.space import MultiGrid
from bank_agent import Bank

class Depositor(Agent):
    def __init__(self, unique_id, model):
        super().__init__(unique_id, model)
        self.balance = 100
        self.withdraw_prob = self.random.uniform(0.01, 0.2)  # Probability of withdrawing
        self.exit_prob = self.random.uniform(0.01, 0.05)  # Probability of exiting the system
        self.bank = None
        self.owns_account = False
        self.depositor_exit = False
    
    def decide_period_actions(self):
        if self.random.random() < self.withdraw_prob:
            self.withdraw_or_deposit()
    
    def find_bank(self):
        available_banks = [bank for bank in self.model.schedule.agents if isinstance(bank, Bank) and bank.solvent]
        if available_banks:
            bank = self.random.choice(available_banks)
            self.bank = bank
            self.owns_account = True
            bank.deposits += self.balance
            bank.reserves += self.balance
            print(f"Depositor {self.unique_id} opened an account with Bank {bank.unique_id}.")
    
    def withdraw_or_deposit(self):
        if self.owns_account and self.bank and self.random.random() < self.withdraw_prob:
            # Withdraw funds
            if self.random.random() < self.exit_prob:
                # Depositor exits the system
                self.exit_system()
            else:
                # Transfer to another bank
                self.transfer_funds()
    
    def transfer_funds(self):
        old_bank = self.bank
        old_bank.deposits -= self.balance
        old_bank.reserves -= self.balance
        self.owns_account = False
        self.find_bank()

    def exit_system(self):
        print(f"Depositor {self.unique_id} exited the system.")
        if self.bank:
            self.bank.deposits -= self.balance
            self.bank.reserves -= self.balance
        self.depositor_exit = True
        self.owns_account = False
        self.bank = None

    def step(self):
        if not self.owns_account:
            self.find_bank()
        
        self.decide_period_actions()
        self.withdraw_or_deposit()