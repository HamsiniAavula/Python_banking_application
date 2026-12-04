from datetime import datetime
from uuid import uuid4

from abc import ABC, abstractmethod
#task 1- customer class
class Customer:
    def __init__(self,customer_id:int,name:str,email:str):
        self.customer_id=customer_id
        self.name=name
        self.email=email
        #pass

class Account(ABC):
    def __init__(self, account_number: str, customer: Customer,opening_balance: float):
        self.account_number = account_number
        self.balance = opening_balance
        self.customer=customer

    def deposit(self, amount: float):
        # TODO: validate amount and update balance
        if amount<=0:
            raise ValueError("Deposit amount must be +ve")
        self.balance+=amount
        print(f"Deposited amount: ₹{amount}")

      
    @abstractmethod
    def withdraw(self, amount: float):
        pass

    def get_balance(self) -> float:
        return self.balance


class SavingsAccount(Account):
    MINIMUM_BALANCE = 1000

    def withdraw(self, amount: float):
        # TODO: validate amount and preserve minimum balance
        if amount<=0:
            raise ValueError("Withdraw amount must be +ve")
        if self.balance - amount < self.MINIMUM_BALANCE:
            raise ValueError("Minimum balance of ₹1000 must be maintained")
        self.balance-=amount
        print(f"Withdrawn amount: ₹{amount}")


class CurrentAccount(Account):
    OVERDRAFT_LIMIT = 5000
    def withdraw(self, amount: float):
        # TODO: allow balance to go down to -5000, but not below
        if amount<=0:
            raise ValueError("Withdraw amount must be +ve")
        if self.balance - amount < -self.OVERDRAFT_LIMIT:
            raise ValueError("Overdraft limit of ₹5000 exceeded")
        self.balance-=amount
        print(f"Withdrawn amount: ₹{amount}")
#added another account
class SalaryAccount(Account):
    def withdraw(self, amount: float):
        if amount <= 0:
            raise ValueError("Withdrawal amount must be positive")
        if amount > self.balance:
            raise ValueError("Insufficient balance")
        self.balance -= amount
#transaction
#per single transaction
class Transaction:
    def __init__(self, transaction_type, amount,
                 account_number, related_account=None):

        self.transaction_id = str(uuid4())[:8]
        self.transaction_type = transaction_type
        self.amount = amount
        self.timestamp = datetime.now()
        self.account_number = account_number
        self.related_account = related_account

    def __str__(self):
        return (
            f"ID: {self.transaction_id} | "
            f"Type: {self.transaction_type} | "
            f"Amount: ₹{self.amount} | "
            f"Account: {self.account_number} | "
            f"Time: {self.timestamp}"
        )
#storing and retrieving transaction
class TransactionRepository:
    def __init__(self):
        self.transactions = []

    def save(self, transaction):
        self.transactions.append(transaction)

    def get_all(self):
        return self.transactions

    def get_by_account(self, account_number):
        return [
            t for t in self.transactions
            if t.account_number == account_number
            or t.related_account == account_number
        ]

#notification service
from abc import ABC, abstractmethod

# Common interface
class NotificationService(ABC):

    @abstractmethod
    def send(self, message: str):
        pass


# Basic notification
class ConsoleNotificationService(NotificationService):

    def send(self, message: str):
        print("Notification:", message)


# Base Decorator
class NotificationDecorator(NotificationService):

    def __init__(self, service: NotificationService):
        self.service = service


# SMS Decorator
class SMSNotificationDecorator(NotificationDecorator):

    def send(self, message: str):
        print("SMS Alert:", message)
        self.service.send(message)


# Email Decorator
class EmailNotificationDecorator(NotificationDecorator):

    def send(self, message: str):
        print("Email Alert:", message)
        self.service.send(message)


# Combining decorators
notifier = ConsoleNotificationService()

notifier = SMSNotificationDecorator(notifier)

notifier = EmailNotificationDecorator(notifier)

notifier.send("₹2,000 credited to account SB1001")
#transaction service
class TransactionService:
    def __init__(self, repository: TransactionRepository,
                 notifier: NotificationService):

        self.repository = repository
        self.notifier = notifier

    def deposit(self, account, amount):

        account.deposit(amount)

        transaction = Transaction(
            "DEPOSIT", amount, account.account_number
        )

        self.repository.save(transaction)

        self.notifier.send(
            f"₹{amount} deposited successfully"
        )

    def withdraw(self, account, amount):

        account.withdraw(amount)

        transaction = Transaction(
            "WITHDRAW", amount, account.account_number
        )

        self.repository.save(transaction)

        self.notifier.send(
            f"₹{amount} withdrawn successfully"
        )

    def transfer(self, from_account, to_account, amount):

        if amount <= 0:
            raise ValueError("Transfer amount must be positive")

        if from_account.account_number == to_account.account_number:
            raise ValueError("Cannot transfer to the same account")

        # Withdraw from sender
        from_account.withdraw(amount)

        # Deposit into receiver
        to_account.deposit(amount)

        transaction = Transaction(
            "TRANSFER",
            amount,
            from_account.account_number,
            to_account.account_number
        )

        self.repository.save(transaction)

        self.notifier.send(
            f"₹{amount} transferred successfully from "
            f"{from_account.account_number} to "
            f"{to_account.account_number}"
        )

    def show_history(self, account_number):

        transactions = self.repository.get_by_account(account_number)

        print("\n--- Transaction History ---")

        for transaction in transactions:
            print(transaction)
#Exercise 3
class AccountFactory:

    @staticmethod
    def create_account(account_type: str,
                       account_number: str,
                       customer: Customer,
                       opening_balance: float) -> Account:

        account_type = account_type.lower()

        if account_type == "savings":
            return SavingsAccount(
                account_number, customer, opening_balance
            )

        elif account_type == "current":
            return CurrentAccount(
                account_number, customer, opening_balance
            )

        elif account_type == "salary":
            return SalaryAccount(
                account_number, customer, opening_balance
            )

        else:
            raise ValueError(
                f"Unsupported account type: {account_type}"
            )
#exercise 4
class AuditLogger:
    _instance = None

    def __new__(cls):
        if cls._instance is None:
            cls._instance = super().__new__(cls)
            cls._instance.logs = []

        return cls._instance

    def log(self, message: str):
        self.logs.append(message)
        print("[AUDIT]", message)

    def get_logs(self):
        return self.logs

class BankingApplication:

    def __init__(self):

        self.customers = {}
        self.accounts = {}

        self.repository = TransactionRepository()

        # Decorator composition
        notifier = ConsoleNotificationService()
        notifier = SMSNotificationDecorator(notifier)
        notifier = EmailNotificationDecorator(notifier)

        self.transaction_service = TransactionService(
            self.repository, notifier
        )

    def create_customer(self):

        try:
            customer_id = int(input("Customer ID: "))

            if customer_id in self.customers:
                raise ValueError("Customer ID already exists")

            name = input("Customer Name: ")
            email = input("Email: ")

            customer = Customer(customer_id, name, email)

            self.customers[customer_id] = customer

            print("Customer created successfully!")

        except ValueError as e:
            print("Error:", e)

    def open_account(self):

        try:
            customer_id = int(input("Enter Customer ID: "))

            if customer_id not in self.customers:
                raise ValueError("Customer not found")

            account_number = input("Enter Account Number: ")

            if account_number in self.accounts:
                raise ValueError("Account number already exists")

            account_type = input(
                "Account type (savings/current): "
            ).lower()

            opening_balance = float(
                input("Opening balance: ₹")
            )

            account = AccountFactory.create_account(
                account_type,
                account_number,
                self.customers[customer_id],
                opening_balance
            )

            self.accounts[account_number] = account

            AuditLogger().log(
                f"Account created: {account_number}"
            )

            print("Account created successfully!")

        except ValueError as e:
            print("Error:", e)

    def get_account(self):

        account_number = input("Enter Account Number: ")

        if account_number not in self.accounts:
            raise ValueError("Account not found")

        return self.accounts[account_number]

    def deposit(self):

        try:
            account = self.get_account()
            amount = float(input("Deposit amount: ₹"))

            self.transaction_service.deposit(account, amount)

        except ValueError as e:
            print("Error:", e)

    def withdraw(self):

        try:
            account = self.get_account()
            amount = float(input("Withdrawal amount: ₹"))

            self.transaction_service.withdraw(account, amount)

        except ValueError as e:
            print("Error:", e)

    def transfer(self):

        try:
            print("FROM ACCOUNT")
            from_account = self.get_account()

            print("TO ACCOUNT")
            to_account = self.get_account()

            amount = float(input("Transfer amount: ₹"))

            self.transaction_service.transfer(
                from_account, to_account, amount
            )

        except ValueError as e:
            print("Error:", e)

    def view_balance(self):

        try:
            account = self.get_account()

            print("Customer:", account.customer.name)
            print("Account:", account.account_number)
            print("Balance: ₹", account.get_balance())

        except ValueError as e:
            print("Error:", e)

    def view_history(self):

        try:
            account = self.get_account()

            self.transaction_service.show_history(
                account.account_number
            )

        except ValueError as e:
            print("Error:", e)

    def show_audit_log(self):

        print("\n--- AUDIT LOG ---")

        for entry in AuditLogger().get_logs():
            print(entry)

    def run(self):

        while True:

            print("\n========== BANKING APPLICATION ==========")
            print("1. Create Customer")
            print("2. Open Account")
            print("3. Deposit")
            print("4. Withdraw")
            print("5. Transfer Funds")
            print("6. View Account Balance")
            print("7. View Transaction History")
            print("8. View Audit Log")
            print("9. Exit")

            choice = input("Enter your choice: ")

            if choice == "1":
                self.create_customer()

            elif choice == "2":
                self.open_account()

            elif choice == "3":
                self.deposit()

            elif choice == "4":
                self.withdraw()

            elif choice == "5":
                self.transfer()

            elif choice == "6":
                self.view_balance()

            elif choice == "7":
                self.view_history()

            elif choice == "8":
                self.show_audit_log()

            elif choice == "9":
                print("Thank you for using our banking application!")
                break

            else:
                print("Invalid choice. Try again.")

if __name__ == "__main__":
    app = BankingApplication()
    app.run()
