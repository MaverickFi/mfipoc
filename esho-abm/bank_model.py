# import Mes
from mesa.time import RandomActivation
from mesa.space import MultiGrid
from mesa.model import Model
from bank_agent import Bank
from saver_agent import Saver
from loan_agent import Loan

class BankModel(Model):
    def __init__(self, N_banks, N_savers, N_loans):
        super().__init__()  
        self.num_banks = N_banks
        self.num_savers = N_savers
        self.num_loans = N_loans
        self.schedule = RandomActivation(self)
        self.grid = MultiGrid(10, 10, True)
        
        # Create banks
        for i in range(self.num_banks):
            bank = Bank(i, self)
            self.schedule.add(bank)
            self.grid.place_agent(bank, (self.random.randrange(10), self.random.randrange(10)))

        # Create savers
        for i in range(self.num_savers):
            saver = Saver(i + self.num_banks, self)
            self.schedule.add(saver)

        # Create loans
        self.loans = []
        for i in range(self.num_loans):
            loan = Loan(i + self.num_banks + self.num_savers, self, amount=self.random.randint(50, 200))
            self.schedule.add(loan)
            self.loans.append(loan)
    
    def step(self):
        self.schedule.step()
