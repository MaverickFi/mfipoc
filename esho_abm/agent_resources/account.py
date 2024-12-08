
class Account():
    """
    Represents an account for a depositor.
    
    Attributes:
        account_type (str): The type of account.
        depositor_id (int): The ID of the depositor.
        balance (float): The amount in the account.

    Methods:
        account_deposit(self, amount:float) -> None:
            Deposits an amount into the account.
        account_withdraw(self, amount:float) -> None:
            Withdraws an amount from the account.
        get_amount(self) -> float:
            Returns the amount in the account.
        get_account_type(self) -> str:
            Returns the type of the account.
        get_depositor_id(self) -> int:
            Returns the ID of the depositor.
    """

    def __init__(self, account_type:str, depositor_id:int,  balance:float):
        self.account_type = account_type
        self.depositor_id = depositor_id
        self.balance = balance

    def __str__(self) -> str:
        return f"Account {self.account_type} for depositor {self.depositor_id} with amount {self.balance}."
    
    def __repr__(self) -> str:
        return f"Account {self.account_type} for depositor {self.depositor_id} with amount {self.balance}."
    
    def get_amount(self) -> float:
        return self.balance
    
    def get_account_type(self) -> str:
        return self.account_type
    
    def get_depositor_id(self) -> int:
        return self.depositor_id
    
    def account_deposit(self, amount:float) -> None:
        self.balance += amount

    def account_withdraw(self, amount:float) -> None:
        self.balance -= amount
