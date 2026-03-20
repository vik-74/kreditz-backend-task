from datetime import date

from src.process import categorize_transaction, find_duplicate_keys


class DummyTransaction:
    def __init__(self, account_id, booking_date, amount, description):
        self.account_id = account_id
        self.booking_date = booking_date
        self.amount = amount
        self.description = description


def test_categorize_salary():
    assert categorize_transaction("Monthly Salary") == "Income"


def test_categorize_transfer():
    assert categorize_transaction("Transfer monthly savings") == "Internal Transfer"


def test_categorize_expense():
    assert categorize_transaction("Nelly.com") == "Expense"


def test_find_duplicate_keys():
    tx1 = DummyTransaction(1, date(2024, 9, 25), -500.0, "Transfer monthly savings")
    tx2 = DummyTransaction(1, date(2024, 9, 25), -500.0, "Transfer monthly savings")
    tx3 = DummyTransaction(1, date(2024, 9, 25), -700.0, "Another payment")

    duplicates = find_duplicate_keys([tx1, tx2, tx3])

    expected_key = (
        1,
        date(2024, 9, 25),
        500.0,
        "transfer monthly savings",
    )

    assert expected_key in duplicates