# import Mesa submodules
from mesa.time import RandomActivation
from mesa.space import MultiGrid
from mesa.model import Model
from agents.bank_agent import Bank
from agents.depositor_agent import Depositor
from agents.depositor_csv_agent import DepositorCSV, DepositorType
# from agents.loan_agent import Loan
from agent_resources.IR import *
from mesa.datacollection import DataCollector
import logging
from datetime import datetime
import utils.modelquery as mq
import pandas as pd
import toml
from typing import Optional

config = toml.load('config.toml')
# TODO: add argparse for config file
# TODO: confirm config import does not break run.py

logger = logging.getLogger(__name__)

date_str = str(datetime.today())



class BankSystemModel(Model):
    def __init__(self, config, depositor_data:list[pd.DataFrame]| pd.DataFrame):
        super().__init__()  
        self.config = config
        self.num_banks = self.config['model']['number_of_banks']
        if config['model']['number_of_depositors'] == 'csv':
            self.num_depositors = len(depositor_data)
        else:
            self.num_depositors = self.config['model']['number_of_depositors']
        # self.num_loans = self.config['model']['number_of_loans']
        self.schedule = RandomActivation(self)

        logger.info(f"BankModel initialized with {self.num_banks} banks, {self.num_depositors} depositors.")
        self.current_period = 0
        self.num_periods = self.config['model']['simulation_runtime']
        self.risk_free_rate_mechanism = RiskFreeRateMechanism(self.num_periods)
        self.base_interest_rate = self.config['exogenous']['interest_rate_static']
        self.base_deposit_level = self.config['bank_agent']['deposit_level']
        self.mft_deposit_level = self.config['mft_system']['mft_agg_deposit_level']
        self.mft_interest_rate = self.config['mft_system']['interest_rate']
        self.mft_withdrawal_rate = self.config['mft_system']['withdrawal_rate']
        self.mean_withdrawal_rate = self.compute_mean_withdrawal_rate()
        logger.info(f"Mean withdrawal rate: {self.mean_withdrawal_rate}.")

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


           
        else:
            self.setup_multiple_banks(bank_count=self.num_banks, depositor_data=depositor_data) # default is 2
            self.setup_mfts()


        # TODO Fix this. 
        self.dc_depositors = DataCollector(
            model_reporters={"Run Deposits": self.depositor_get_total_deposits, 
                            }
        )   
        self.dc_banks = DataCollector(
            model_reporters={"BankTotal Deposits": self.bank_get_total_deposits, 
                            }
        )
    

    def setup_mfts(self):
        # self.risk_free_rate_mechanism = RiskFreeRateMechanism(self.num_periods)
        # self.base_interest_rate = self.config['exogenous']['interest_rate_static']
        # self.base_deposit_level = self.config['bank_agent']['deposit_level']
        # self.mft_deposit_level = self.config['mft_system']['mft_agg_deposit_level']
        # self.mft_interest_rate = self.config['mft_system']['interest_rate']
        # self.mft_withdrawal_rate = self.config['mft_system']['withdrawal_rate']
        # self.mean_withdrawal_rate = self.compute_mean_withdrawal_rate()
        # for i in range(self.num_banks):
        #     mft = MFT(i, self)
        #     self.schedule.add(mft)
        #     self.mfts.append(mft)

        class MFT:
            def __init__(self, model):
                # self.unique_id = unique_id
                self.model = model
                self.risk_free_rate_mechanism = RiskFreeRateMechanism(self.model.num_periods)
                self.base_interest_rate = self.model.config['exogenous']['interest_rate_static']
                self.base_deposit_level = self.model.config['bank_agent']['deposit_level']
                self.mft_deposit_level = self.model.config['mft_system']['mft_agg_deposit_level']
                self.mft_interest_rate = self.model.config['mft_system']['interest_rate']
                self.mft_withdrawal_rate = self.model.config['mft_system']['withdrawal_rate']
                self.mean_withdrawal_rate = self.model.compute_mean_withdrawal_rate()
                logger.info(f"Mean withdrawal rate: {self.mean_withdrawal_rate}.")

        mft_definition = {
            'CONSERVATIVE_SAVER': {
                'mft_deposit_level': 1000000,
                'mft_interest_rate': 0.03,
                'mft_withdrawal_rate': 0.02
            },
            'RATE_CHASER': {
                'mft_deposit_level': 2000000,
                'mft_interest_rate': 0.05,
                'mft_withdrawal_rate': 0.03
            },
            'CASUAL_DEPOSITOR': {
                'mft_deposit_level': 500000,
                'mft_interest_rate': 0.02,
                'mft_withdrawal_rate': 0.01
            }
        }
        
        # make mft from dictionary vals and DepositorType
        for i in range(len(DepositorType)):
            mft = MFT(i, self)
            # self.schedule.add(mft)
            self.mfts.append(mft)
            logger.info(f"MFT {mft.unique_id} created")





    def compute_mean_withdrawal_rate(self):
        alpha = 0.1 # Sensitivity to interest rate changes
        beta = 0.01  # Sensitivity to deposit level changes
        return self.mft_withdrawal_rate + alpha * (self.mft_interest_rate - self.base_interest_rate) + beta * (self.mft_deposit_level - self.base_deposit_level)

        # # Initialize key variables
        # aggregate_deposit_level = 10000000  # Total deposits in the system
        # interest_rate = 0.05  # Initial interest rate (5%)
        # withdrawal_rate = 0.02  # Initial average withdrawal rate (2% of total deposits)



    def setup_multiple_banks(self, bank_count: int, depositor_data: Optional[list[pd.DataFrame]]):
        """
        Set up multiple banks and create depositor agents. Assign depositors to banks.

        Args:
            bank_count (int): Number of banks to create.
            depositor_data (list[pd.DataFrame], optional): Data for depositors, when loaded from CSV. Defaults to None.
        """
        self.banks = []
        for i in range(bank_count):
            bank = Bank(i, self)
            bank.depositors = []  # Initialize depositors list
            self.schedule.add(bank)
            self.banks.append(bank)
            logger.info(f"Bank {bank.unique_id} created")
        
        # # Create depositor agents
        # if self.config['model']['number_of_depositors'] != 'csv':
        #     for i in range(self.num_depositors):
        #         depositor = Depositor(i + self.num_banks, self)
        #         self.schedule.add(depositor)
        #         # Assign depositor to a bank (round-robin or other logic)
        #         bank = self.banks[i % bank_count]
        #         depositor.bank = bank
        #         bank.depositors.append(depositor)
        #         logger.info(f"Depositor {depositor.unique_id} created in bank {bank.unique_id}")
        
        if self.config['model']['number_of_depositors'] == 'csv' and isinstance(depositor_data, list):
            bank_map = {bank.unique_id: bank for bank in self.banks}  # Create a mapping of banks by ID
            logger.info(f"Setting up banks from CSV. Bank map: {bank_map}.")
            logger.info(f"Length of depositor data: {len(depositor_data)}.")
            for df in depositor_data:
                for i, row in df.iterrows():
                    logger.info(f"Depositor raw data: {row}.")
                    try:
                        depositor = DepositorCSV(i + self.num_banks, self, depositor_raw_data=row)
                        self.schedule.add(depositor)
                        logger.info(f"Depositor {depositor.unique_id} created and added to schedule.")
                        
                        # Assign depositor to appropriate bank by bank_id
                        bank = bank_map.get(row['bank_id'])
                        if bank:
                            depositor.bank = bank
                            bank.depositors.append(depositor)
                            logger.info(f"Depositor {depositor.unique_id} created in Bank {depositor.bank.unique_id}")
                        else:
                            raise KeyError(f"Bank ID {row['bank_id']} not found for Depositor {depositor.unique_id}")
                    except Exception as e:
                        logger.warning(f"Depositor {i + self.num_banks} not created. Error: {e}")
        
        
        calc_depositors = [len(bank.depositors) for bank in self.banks]
        sum_depositors = sum(calc_depositors)
        logger.info(f"Bank setup complete. Number of banks: {len(self.banks)}. Number of depositors: {sum_depositors}.")
        logger.info(f"Depositors per bank: {calc_depositors}.")
        logger.info(f"Length of schedule: {len(self.schedule.agents)}.")
        # print uniqueid, name, bank for all depositors 
        logger.info("DepositorCSV agents in schedule: ")
        for depositor in self.schedule.agents:
            if isinstance(depositor, DepositorCSV):
                logger.info(f"DepositorCSV {depositor.unique_id} in Bank {depositor.bank.unique_id}")


    def get_bank_by_id(self, bank_id:int) -> Bank|None:
        for agent in self.schedule.agents:
            if isinstance(agent, Bank) and agent.unique_id == bank_id:
                return agent
        return None
    
    
    def step(self):
        logger.info(f"\nCurrent period (tick): {self.current_period}.\n")
        self.schedule.step()
        # self.dc_depositors.collect(self)
        # self.dc_banks.collect(self)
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
    
    # TODO Fix this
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


            

        # # Create loans
        # self.loans = []
        # for i in range(self.num_loans):
        #     loan = Loan(i + self.num_banks + self.num_depositors, self, amount=self.random.randint(config['loan_agent']['loan_amount_min'], config['loan_agent']['loan_amount_max']))
        #     self.schedule.add(loan)
        #     self.loans.append(loan)
        #     logger.info(f"Loan {loan.unique_id} created at {loan.pos}")

    
    # def setup_multiple_banks(self, bank_count:int, depositor_data:list[pd.DataFrame]):
    #     banks = []
    #     for i in range(bank_count):
    #         bank = Bank(i, self)
    #         self.schedule.add(bank)
    #         banks.append(bank)  # Keep track of banks
    #         logger.info(f"Bank {bank.unique_id} created")
        
    #     # create depositor agents
    #     if self.config['model']['number_of_depositors'] != 'csv':
    #         for i in range(self.num_depositors):
    #             depositor = Depositor(i + self.num_banks, self)
    #             self.schedule.add(depositor)
    #             # Assign depositor to a bank (e.g., round-robin or other logic)
    #             bank = banks[i % bank_count]
    #             depositor.bank = bank
    #             bank.depositors.append(depositor)
    #             logger.info(f"Depositor {depositor.unique_id} created in bank {bank.unique_id}")
        
    #     elif self.config['model']['number_of_depositors'] == 'csv':
    #         if isinstance(depositor_data, list):
    #             for df in depositor_data:
    #                 for i in range(len(df)):
    #                     depositor = DepositorCSV(i + self.num_banks, self, df.iloc[i])
    #                     self.schedule.add(depositor)
    #                     # assign depositor to appropriate bank by bank_id
    #                     bank = self.get_bank_by_id(df.iloc[i]['bank_id'])
    #                     if bank:
    #                         depositor.bank = bank
    #                         bank.depositors.append(depositor)
    #                         logger.info(f"Depositor {depositor.unique_id} created in bank {depositor.bank.unique_id}")
                



class MFT:
    def __init__(self, unique_id, model):
        self.unique_id = unique_id
        self.model = model
        self.risk_free_rate_mechanism = RiskFreeRateMechanism(self.model.num_periods)
        self.base_interest_rate = self.model.config['exogenous']['interest_rate_static']
        self.base_deposit_level = self.model.config['bank_agent']['deposit_level']
        self.mft_deposit_level = self.model.config['mft_system']['mft_agg_deposit_level']
        self.mft_interest_rate = self.model.config['mft_system']['interest_rate']
        self.mft_withdrawal_rate = self.model.config['mft_system']['withdrawal_rate']
        self.mean_withdrawal_rate = self.model.compute_mean_withdrawal_rate()
        logger.info(f"Mean withdrawal rate: {self.mean_withdrawal_rate}.")
