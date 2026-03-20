from collections import defaultdict

from src.db import SessionLocal
from src.models import Transaction

# Transactions above this absolute amount are flagged as high value anomalies.
HIGH_VALUE_THRESHOLD = 10000.0


def categorize_transaction(description: str) -> str:
    """
    Categorize a transaction using a small rule-based approach.
    The rules are intentionally simple and transparent for this exercise.
    """
    text = (description or "").lower().strip()

    # Core exercise rules.
    if "salary" in text:
        return "Income"
    if "transfer" in text:
        return "Internal Transfer"

    # Small practical extensions to make the categorization slightly stronger.
    if "refund" in text:
        return "Income"
    if "swish" in text:
        return "Internal Transfer"

    # Default fallback.
    return "Expense"


def build_duplicate_key(transaction) -> tuple:
    """
    Build a normalized duplicate-detection key.
    Duplicate detection is done per account using:
    - booking date
    - absolute amount
    - normalized description
    """
    return (
        transaction.account_id,
        transaction.booking_date,
        abs(transaction.amount or 0),
        (transaction.description or "").strip().lower(),
    )


def find_duplicate_keys(transactions):
    """
    Return the set of keys that appear more than once.
    This makes it easy to flag all duplicate transactions in a second pass.
    """
    counts = defaultdict(int)

    for tx in transactions:
        key = build_duplicate_key(tx)
        counts[key] += 1

    return {key for key, count in counts.items() if count > 1}


def process_transactions() -> None:
    """
    Process all stored transactions:
    1. assign category
    2. flag anomalies
    3. store results back in the database
    """
    session = SessionLocal()

    try:
        transactions = session.query(Transaction).all()
        duplicate_keys = find_duplicate_keys(transactions)

        processed_count = 0
        anomaly_count = 0

        for tx in transactions:
            tx.category = categorize_transaction(tx.description)

            reasons = []

            # Rule 1: high-value anomaly.
            if abs(tx.amount or 0) > HIGH_VALUE_THRESHOLD:
                reasons.append("HIGH_VALUE")

            # Rule 2: duplicate anomaly.
            if build_duplicate_key(tx) in duplicate_keys:
                reasons.append("DUPLICATE")

            tx.is_anomaly = bool(reasons)
            tx.anomaly_reason = ",".join(reasons) if reasons else None

            if tx.is_anomaly:
                anomaly_count += 1

            processed_count += 1

        session.commit()
        print(f"Processed transactions: {processed_count}")
        print(f"Flagged anomalies: {anomaly_count}")

    except Exception as error:
        session.rollback()
        print(f"Error during processing: {error}")
        raise
    finally:
        session.close()