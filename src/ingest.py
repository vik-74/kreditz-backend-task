import json
from datetime import datetime
from pathlib import Path

from src.db import SessionLocal
from src.models import Account, Balance, IngestionFile, Transaction


def parse_date(date_str: str):
    """Parse a YYYY-MM-DD string into a date object."""
    if not date_str:
        return None
    return datetime.strptime(date_str, "%Y-%m-%d").date()


def normalize_description(remittance_information) -> str:
    """
    Convert the source remittance_information field into a single text string.
    The source can store the description as a list even when it only contains one item.
    """
    if not remittance_information:
        return ""

    if isinstance(remittance_information, list):
        return " | ".join(str(item).strip() for item in remittance_information if item)

    return str(remittance_information).strip()


def validate_transaction_payload(tx: dict) -> bool:
    """Perform minimal validation before inserting a transaction."""
    required_fields = ["bank_account_id", "transaction_amount", "booking_date"]

    for field in required_fields:
        if field not in tx or tx.get(field) is None:
            return False

    amount_data = tx.get("transaction_amount", {})
    if "amount" not in amount_data:
        return False

    return True


def ingest_json(file_path: str) -> None:
    """
    Read the source JSON file and insert accounts, balances, and transactions into the database.
    """
    path = Path(file_path)

    with path.open("r", encoding="utf-8") as file:
        payload = json.load(file)

    accounts_data = payload.get("accounts", [])
    transactions_data = payload.get("transactions", [])

    session = SessionLocal()

    try:
        ingestion_file = IngestionFile(source_file_name=path.name)
        session.add(ingestion_file)
        session.flush()

        imported_accounts = 0
        imported_balances = 0
        imported_transactions = 0
        skipped_transactions = 0
        unmatched_transactions = 0

        account_map = {}

        # Insert accounts and balances first.
        for acc in accounts_data:
            account_id_data = acc.get("account_id", {}) or {}
            other_account_id = account_id_data.get("other", {}) or {}
            account_servicer = acc.get("account_servicer", {}) or {}

            account = Account(
                ingestion_file_id=ingestion_file.id,
                uid=acc.get("uid"),
                holder_name=acc.get("name"),
                details=acc.get("details"),
                product=acc.get("product"),
                currency=acc.get("currency"),
                iban=account_id_data.get("iban"),
                bban=other_account_id.get("identification"),
                identification_hash=acc.get("identification_hash"),
                bic_fi=account_servicer.get("bic_fi"),
                cash_account_type=acc.get("cash_account_type"),
            )
            session.add(account)
            session.flush()

            account_map[account.uid] = account
            imported_accounts += 1

            for balance_group in acc.get("balances", []):
                for bal in balance_group.get("balances", []):
                    balance_amount = bal.get("balance_amount", {}) or {}

                    balance = Balance(
                        account_id=account.id,
                        balance_name=bal.get("name"),
                        balance_type=bal.get("balance_type"),
                        amount=balance_amount.get("amount", 0.0),
                        currency=balance_amount.get("currency", acc.get("currency", "SEK")),
                        reference_date=parse_date(bal.get("reference_date")),
                        last_change_date_time=bal.get("last_change_date_time"),
                        last_committed_transaction=bal.get("last_committed_transaction"),
                    )
                    session.add(balance)
                    imported_balances += 1

        session.flush()

        # Read existing transaction keys once to make repeated ingestion safer.
        existing_keys = {
            (tx.account_id, tx.external_transaction_id)
            for tx in session.query(Transaction.account_id, Transaction.external_transaction_id).all()
        }

        # Insert transactions.
        for tx in transactions_data:
            if not validate_transaction_payload(tx):
                skipped_transactions += 1
                continue

            bank_account_id = tx.get("bank_account_id")
            account = account_map.get(bank_account_id)

            if not account:
                unmatched_transactions += 1
                continue

            amount_data = tx.get("transaction_amount", {}) or {}
            raw_amount = float(amount_data.get("amount", 0.0))
            indicator = tx.get("credit_debit_indicator")

            signed_amount = raw_amount
            if indicator == "DBIT":
                signed_amount = -abs(raw_amount)
            elif indicator == "CRDT":
                signed_amount = abs(raw_amount)

            external_transaction_id = (
                str(tx.get("entry_reference")) if tx.get("entry_reference") is not None else None
            )

            duplicate_key = (account.id, external_transaction_id)
            if external_transaction_id is not None and duplicate_key in existing_keys:
                skipped_transactions += 1
                continue

            transaction = Transaction(
                account_id=account.id,
                external_transaction_id=external_transaction_id,
                bank_account_id=bank_account_id,
                booking_date=parse_date(tx.get("booking_date")),
                value_date=parse_date(tx.get("value_date")),
                transaction_date=parse_date(tx.get("transaction_date")),
                amount=signed_amount,
                currency=amount_data.get("currency", account.currency),
                credit_debit_indicator=indicator,
                description=normalize_description(tx.get("remittance_information")),
                raw_status=tx.get("status"),
            )
            session.add(transaction)

            if external_transaction_id is not None:
                existing_keys.add(duplicate_key)

            imported_transactions += 1

        session.commit()

        print("Database import completed successfully")
        print(f"Imported accounts: {imported_accounts}")
        print(f"Imported balances: {imported_balances}")
        print(f"Imported transactions: {imported_transactions}")
        print(f"Skipped transactions: {skipped_transactions}")
        print(f"Unmatched transactions: {unmatched_transactions}")

    except Exception as error:
        session.rollback()
        print(f"Error during ingestion: {error}")
        raise
    finally:
        session.close()