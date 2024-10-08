from mesa import Agent, Model
from mesa.time import RandomActivation
from mesa.space import MultiGrid


class Loan(Agent):
    def __init__(self, unique_id, model, amount):
        super().__init__(unique_id, model)
        self.amount = amount
        self.approved = False
        self.default_prob = self.random.uniform(0.01, 0.2)
        self.loan_solvent = True
    
    def step(self):
        # Loan has a chance of defaulting each step
        if self.approved and self.random.random() < self.default_prob:
            self.default_loan()
    
    def default_loan(self):
        self.loan_solvent = False
        print(f"Loan {self.unique_id} has defaulted!")
        # Inform the bank holding this loan
        for bank in self.model.schedule.agents:
            if isinstance(bank, Bank) and self in bank.loan_book:
                bank.defaulted_loans += self.amount
                bank.loans -= self.amount
                bank.equity -= self.amount * 0.5  # Loss due to default
                print(f"Bank {bank.unique_id} lost {self.amount * 0.5} due to loan default.")
