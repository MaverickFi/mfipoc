# import Mes
from mesa.time import RandomActivation
from mesa.space import MultiGrid
from mesa.model import Model
from bank_agent import Bank
from depositor_agent import Depositor
from loan_agent import Loan
from IR import InterestRateMechanism



class BankModel(Model):
    def __init__(self, N_banks, N_depositors, N_loans, interest_rate_mechanism):
        super().__init__()  
        self.num_banks = N_banks
        self.num_depositors = N_depositors
        self.num_loans = N_loans
        self.interest_rate_mechanism = InterestRateMechanism()
        self.schedule = RandomActivation(self)
        self.grid = MultiGrid(10, 10, True)
        
        # Create banks
        for i in range(self.num_banks):
            bank = Bank(i, self)
            self.schedule.add(bank)
            self.grid.place_agent(bank, (self.random.randrange(10), self.random.randrange(10)))

        # Create savers
        for i in range(self.num_depositors):
            depositor = Depositor(i + self.num_banks, self)
            self.schedule.add(depositor)

        # Create loans
        self.loans = []
        for i in range(self.num_loans):
            loan = Loan(i + self.num_banks + self.num_depositors, self, amount=self.random.randint(50, 200))
            self.schedule.add(loan)
            self.loans.append(loan)
    
    def step(self):
        self.schedule.step()

    def get_bank_by_id(self, bank_id):
        for agent in self.schedule.agents:
            if isinstance(agent, Bank) and agent.unique_id == bank_id:
                return agent
        return None
    
    def get_total_deposits(self):
        total_deposits = 0
        for agent in self.schedule.agents:
            if isinstance(agent, Bank):
                total_deposits += agent.deposits
        return total_deposits
    
    def get_total_reserves(self):
        total_reserves = 0
        for agent in self.schedule.agents:
            if isinstance(agent, Bank):
                total_reserves += agent.reserves
        return total_reserves
    
    def get_total_loans(self):
        total_loans = 0
        for loan in self.loans:
            total_loans += loan.amount
            
