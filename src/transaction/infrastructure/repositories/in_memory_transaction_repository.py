from src.shared.utils.criterial.Criteria import Criteria
from src.transaction.domain.model.Transaction import Transaction
from src.transaction.domain.repositories.transaction_repository import TransactionRepository

class InMemoryTransactionRepository(TransactionRepository):
    def __init__(self):
        self.transactions: list[Transaction] = []

    def get(self) -> list[Transaction]:
        return self.transactions

    def get_by_id(self, id: int) -> Transaction | None:
        for transaction in self.transactions:
            if transaction.id == id:
                return transaction
        return None

    def save(self, transaction: Transaction) -> Transaction:
        self.transactions.append(transaction)
        return transaction

    def delete(self, id: int) -> None:
        self.transactions.remove(next(transaction for transaction in self.transactions if transaction.id == id))

    def update(self, id: int, transaction: Transaction) -> Transaction | None:
        for i, t in enumerate(self.transactions):
            if t.id == id:
                self.transactions[i] = transaction
                return transaction
        return None

    def filter_by_criteria(self, criteria: Criteria) -> list[Transaction] | None:
        filtered_transactions = self.transactions

        if criteria.has_limit():
            filtered_transactions = filtered_transactions[:criteria.limit]

        if criteria.has_offset():
            filtered_transactions = filtered_transactions[criteria.offset:]

        return filtered_transactions if filtered_transactions else []
        