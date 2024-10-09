# import Mes
from mesa.time import RandomActivation
from mesa.space import MultiGrid
from mesa.model import Model
from agents.bank_agent import Bank
from agents.depositor_agent import Depositor
from agents.depositor_csv_agent import DepositorCSV
# from agents.loan_agent import Loan
from IR import InterestRateMechanism
from mesa.datacollection import DataCollector
import logging
from datetime import datetime
import utils.modelquery as mq
import pandas as pd


logger = logging.getLogger(__name__)

date_str = str(datetime.today())

def read_csv_depositor_data(filename:str):
    """
    Reads the CSV file at filename and returns a pandas dataframe.

    Returns:
        df (pandas.DataFrame): A dataframe containing the data from the CSV file.
    """
    df = pd.read_csv(filename)
    return df

depositor_data = read_csv_depositor_data('data/train_sample.csv')

class BankModel(Model):
    def __init__(self, config):
        super().__init__()  
        self.config = config
        self.num_banks = self.config['model']['number_of_banks']
        if config['model']['number_of_depositors'] == 'csv':
            self.num_depositors = len(depositor_data)
        else:
            self.num_depositors = self.config['model']['number_of_depositors']
        self.num_loans = self.config['model']['number_of_loans']
        self.interest_rate_mechanism = InterestRateMechanism()
        self.schedule = RandomActivation(self)
        self.dc_depositors = DataCollector(
            model_reporters={"Run Deposits": self.depositor_get_total_deposits, 
                            }
        )   
        self.dc_banks = DataCollector(
            model_reporters={"BankTotal Deposits": self.bank_get_total_deposits, 
                            }
        )
        logger.info(f"BankModel initialized with {self.num_banks} banks, {self.num_depositors} depositors, and {self.num_loans} loans")
        self.current_period = 0
        self.num_periods = self.config['model']['simulation_runtime']

        if self.num_banks == 1:
            self.bank = Bank(0, self)
            self.schedule.add(self.bank)
            logger.info(f"Bank {self.bank.unique_id} created")
            # create depositor agents 
            if self.config['model']['number_of_depositors'] != 'csv':
                for i in range(self.num_depositors):
                    depositor = Depositor(i + self.num_banks, self)
                    self.schedule.add(depositor)
                    # assign depositor to bank 
                    depositor.bank = self.bank
                    self.bank.depositors.append(depositor)
                    logger.info(f"Depositor {depositor.unique_id} created in bank {self.bank.unique_id}")
                    
            elif self.config['model']['number_of_depositors'] == 'csv':
                for i in range(self.num_depositors):
                    depositor = DepositorCSV(i + self.num_banks, self, depositor_data.iloc[i])
                    self.schedule.add(depositor)
                    # assign depositor to bank 
                    depositor.bank = self.bank
                    self.bank.depositors.append(depositor)
                    logger.info(f"Depositor {depositor.unique_id} created in bank {self.bank.unique_id}")

            else:
                raise ValueError("Invalid number of depositors. Please specify 'csv' or an integer.")


            # # create loans
            # for i in range(self.num_loans):
            #     loan = Loan(i + self.num_banks + self.num_depositors, self, amount=self.random.randint(config['loan_agent']['loan_amount_min'], config['loan_agent']['loan_amount_max']))
            #     self.schedule.add(loan)
            #     self.bank.loans.append(loan)
            #     logger.info(f"Loan {loan.unique_id} created in bank {self.bank.unique_id}")
        else:
            for i in range(self.num_banks):
                bank = Bank(i, self)
                self.schedule.add(bank)
                logger.info(f"Bank {bank.unique_id} created")

        # # Create loans
        # self.loans = []
        # for i in range(self.num_loans):
        #     loan = Loan(i + self.num_banks + self.num_depositors, self, amount=self.random.randint(config['loan_agent']['loan_amount_min'], config['loan_agent']['loan_amount_max']))
        #     self.schedule.add(loan)
        #     self.loans.append(loan)
        #     logger.info(f"Loan {loan.unique_id} created at {loan.pos}")

    def step(self):
        logger.info(f"\nCurrent period (tick): {self.current_period}.\n")
        self.schedule.step()
        self.dc_depositors.collect(self)
        self.dc_banks.collect(self)
        self.current_period += 1
        logger.info(f"Current period: {self.current_period}")

        # End of run 
        if self.current_period == self.num_periods:
            logger.info("End of run")
            self.export_depositor_data(format="csv", directory=self.config['data_output']['export_data_directory'])
            self.export_bank_data(format="csv", directory=self.config['data_output']['export_data_directory'])

    def get_bank_by_id(self, bank_id):
        for agent in self.schedule.agents:
            if isinstance(agent, Bank) and agent.unique_id == bank_id:
                return agent
        return None
    
    # def bank_get_total_deposits(self) -> int:
    #     total_deposits = 0
    #     for depositor in self.bank.depositors:
    #         total_deposits += depositor.current_deposit_amount
        # return total_deposits

    def depositor_get_total_deposits(self):
        deps_total = [dep.current_deposit_amount for dep in self.bank.depositors]
        return deps_total
    
    def bank_get_total_deposits(self) -> int:
        total_deposits = 0
        for agent in self.schedule.agents:
            if isinstance(agent, Bank):
                total_deposits += sum(depositor.current_deposit_amount for depositor in agent.depositors)
        return total_deposits

    # def depositor_get_total_deposits(self) -> int:
    #     total_deposits = 0
    #     for agent in self.schedule.agents:
    #         if isinstance(agent, Depositor):
    #             total_deposits += agent.current_deposit_amount
    #     return total_deposits


    def export_depositor_data(self, format:str, directory:str) -> None:
        if format == "csv":
            df = self.dc_depositors.get_model_vars_dataframe()
            df.to_csv(f"{directory}dx_abm_data_{date_str}.csv")
        elif format == "json":
            df = self.datacollector.get_model_vars_dataframe()
            df.to_json(f"{directory}dx_abm_data_{date_str}.json")
        else:
            raise ValueError("Invalid format. Please specify 'csv' or 'json'.")
            
    def export_bank_data(self, format:str, directory:str) -> None:
        if format == "csv":
            df = self.dc_banks.get_model_vars_dataframe()
            df.to_csv(f"{directory}bx_abm_data_{date_str}.csv")
        elif format == "json":
            df = self.dc_banks.get_model_vars_dataframe()
            df.to_json(f"{directory}dx_abm_data_{date_str}.json")
        else:
            raise ValueError("Invalid format. Please specify 'csv' or 'json'.")

    
    # def get_total_reserves(self) -> int:
    #     total_reserves = 0
    #     for agent in self.schedule.agents:
    #         if isinstance(agent, Depositor):
    #             total_reserves += agent.current_deposit_amount
    #     return total_reserves
    
    # def get_total_loans(self) -> int:
    #     total_loans = 0
    #     if self.num_banks == 1:
    #         # Use the loan.outstanding_balance instead of loan.amount?
    #         # for loan in self.bank.loans:
    #         #     total_loans += loan.outstanding_balance
    #         total_loans = self.bank.loans
    #     else:
    #         # TODO: Work later to self.bank.loans
    #         for bank in self.schedule.agents:
    #             if isinstance(bank, Bank):
    #                 total_loans += bank.loans
    #     return total_loans

    # def get_market_stability(self) -> float:
    #     total_deposits = self.get_total_deposits()
    #     total_loans = self.get_total_loans()
        
    #     # Add a check to prevent division by zero
    #     if total_loans == 0:
    #         return 1.0  # Or another appropriate value for maximum stability
        
    #     return total_deposits / total_loans