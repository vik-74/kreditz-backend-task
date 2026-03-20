import argparse

from src.db import init_db
from src.ingest import ingest_json
from src.process import process_transactions
from src.report import generate_monthly_report


def main() -> None:
    parser = argparse.ArgumentParser(description="Kreditz backend task")
    subparsers = parser.add_subparsers(dest="command")

    subparsers.add_parser("init-db", help="Initialize database")

    ingest_parser = subparsers.add_parser("ingest", help="Ingest JSON file")
    ingest_parser.add_argument("file_path", help="Path to JSON file")

    subparsers.add_parser("process", help="Process transactions")

    report_parser = subparsers.add_parser("report", help="Generate monthly report")
    report_parser.add_argument("--year", type=int, required=True, help="Report year")
    report_parser.add_argument("--month", type=int, required=True, help="Report month")

    args = parser.parse_args()

    if args.command == "init-db":
        init_db()
        print("Database initialized")
    elif args.command == "ingest":
        ingest_json(args.file_path)
    elif args.command == "process":
        process_transactions()
    elif args.command == "report":
        generate_monthly_report(args.year, args.month)
    else:
        parser.print_help()


if __name__ == "__main__":
    main()