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
import toml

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
        logger.info(f"BankModel initialized with {self.num_banks} banks, {self.num_depositors} depositors, and {self.num_loans} loans")
        # Create Bank and Depositor agents
        for i in range(self.num_banks):
            bank = Bank(i, self)
            self.schedule.add(bank)
            logger.info(f"Bank {bank.unique_id} created at {bank.pos}")

        for i in range(self.num_depositors):
            depositor = Depositor(i + self.num_banks, self)
            self.schedule.add(depositor)
            logger.info(f"Depositor {depositor.unique_id} created at {depositor.pos}")

        # Create loans
        self.loans = []
        for i in range(self.num_loans):
            loan = Loan(i + self.num_banks + self.num_depositors, self, amount=self.random.randint(config['loan_agent']['loan_amount_min'], config['loan_agent']['loan_amount_max']))
            self.schedule.add(loan)
            self.loans.append(loan)
            logger.info(f"Loan {loan.unique_id} created at {loan.pos}")

    def step(self):
        self.schedule.step()

    def get_bank_by_id(self, bank_id):
        for agent in self.schedule.agents:
            if isinstance(agent, Bank) and agent.unique_id == bank_id:
                return agent
        return None
    
    def get_total_deposits(self) -> int:
        total_deposits = 0
        for agent in self.schedule.agents:
            if isinstance(agent, Bank):
                total_deposits += agent.deposits
        return total_deposits
    
    def get_total_reserves(self) -> int:
        total_reserves = 0
        for agent in self.schedule.agents:
            if isinstance(agent, Bank):
                total_reserves += agent.reserves
        return total_reserves
    
    def get_total_loans(self) -> int:
        total_loans = 0
        for loan in self.loans:
            total_loans += loan.amount
        return total_loans  # Add this line to return the total

    def get_market_stability(self) -> float:
        total_deposits = self.get_total_deposits()
        total_reserves = self.get_total_reserves()
        total_loans = self.get_total_loans()
        
        # Add a check to prevent division by zero
        if total_loans == 0:
            return 1.0  # Or another appropriate value for maximum stability
        
        return total_reserves / total_loans

    def export_data(self, format:str) -> None:
        if format == "csv":
            df = self.datacollector.get_model_vars_dataframe()
            # df.to_csv("bank_model_data.csv")
            # add directory 1 level up

            df.to_csv(f"dx_abm_data_{date_str}.csv")
        elif format == "json":
            df = self.datacollector.get_model_vars_dataframe()
            df.to_json(f"dx_abm_data_{date_str}.json")
        else:
            raise ValueError("Invalid format. Please specify 'csv' or 'json'.")
            
    # def export_data_to_csv(self):
    #     df = self.datacollector.get_model_vars_dataframe()
    #     df.to_csv("bank_model_data.csv")

    # def export_data_to_json(self):
    #     df = self.datacollector.get_model_vars_dataframe()
    #     df.to_json("bank_model_data.json")

    
