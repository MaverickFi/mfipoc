# import Mes
from mesa.time import RandomActivation
from mesa.space import MultiGrid
from mesa.model import Model
from bank_agent import Bank
from depositor_agent import Depositor
from loan_agent import Loan
from IR import InterestRateMechanism
from mesa.datacollection import DataCollector
import logging
from datetime import datetime

logger = logging.getLogger(__name__)

date_str = str(datetime.today())


class BankModel(Model):
    # def __init__(self, N_banks, N_depositors, N_loans, interest_rate_mechanism):
    def __init__(self, config, interest_rate_mechanism):
        super().__init__()  
        self.num_banks = config['model']['number_of_banks']
        self.num_depositors = config['model']['number_of_depositors']
        self.num_loans = config['model']['number_of_loans']
        self.interest_rate_mechanism = InterestRateMechanism()
        self.schedule = RandomActivation(self)
        # self.grid = MultiGrid(10, 10, True)
        self.datacollector = DataCollector(
            model_reporters={"Total Deposits": "get_total_deposits", 
                             "Total Reserves": "get_total_reserves", 
                             "Total Loans": "get_total_loans"}
        )   
        
        # Create banks
        for i in range(self.num_banks):
            bank = Bank(i, self)
            self.schedule.add(bank)
            # self.grid.place_agent(bank, (self.random.randrange(10), self.random.randrange(10)))
            logger.info(f"Bank {bank.unique_id} created at {bank.pos}")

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

    def export_data(self, format:str):
        if format == "csv":
            df = self.datacollector.get_model_vars_dataframe()
            df.to_csv("bank_model_data.csv")
        elif format == "json":
            df = self.datacollector.get_model_vars_dataframe()
            df.to_json("bank_model_data.json")
        else:
            raise ValueError("Invalid format. Please specify 'csv' or 'json'.")
            