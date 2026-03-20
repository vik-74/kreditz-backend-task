from collections import Counter
from sqlalchemy import extract

from src.db import SessionLocal
from src.models import Account, Transaction


def generate_monthly_report(year: int, month: int) -> None:
    session = SessionLocal()

    try:
        accounts = session.query(Account).all()

        for account in accounts:
            transactions = (
                session.query(Transaction)
                .filter(Transaction.account_id == account.id)
                .filter(extract("year", Transaction.booking_date) == year)
                .filter(extract("month", Transaction.booking_date) == month)
                .all()
            )

            if not transactions:
                print("=" * 60)
                print(f"Account: {account.uid}")
                print(f"Holder: {account.holder_name}")
                print(f"Month: {year}-{month:02d}")
                print("No transactions found.")
                print()
                continue

            total_income = sum(tx.amount for tx in transactions if (tx.amount or 0) > 0)
            total_expenses = sum(abs(tx.amount) for tx in transactions if (tx.amount or 0) < 0)

            category_counts = Counter(tx.category or "Uncategorized" for tx in transactions)
            anomalies = [tx for tx in transactions if tx.is_anomaly]

            print("=" * 60)
            print(f"Account: {account.uid}")
            print(f"Holder: {account.holder_name}")
            print(f"Product: {account.product}")
            print(f"Month: {year}-{month:02d}")
            print(f"Total income: {total_income:.2f} {account.currency}")
            print(f"Total expenses: {total_expenses:.2f} {account.currency}")
            print()

            print("Transaction counts by category:")
            for category, count in sorted(category_counts.items()):
                print(f"- {category}: {count}")

            print()
            print(f"Flagged anomalies: {len(anomalies)}")

            if anomalies:
                for tx in anomalies[:20]:
                    print(
                        f"  {tx.booking_date} | {tx.amount:.2f} {tx.currency} | "
                        f"{tx.description} | {tx.anomaly_reason}"
                    )

                if len(anomalies) > 20:
                    print(f"  ... and {len(anomalies) - 20} more")

            print()

    except Exception as error:
        print(f"Error generating report: {error}")
        raise
    finally:
        session.close()