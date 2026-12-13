"""CLI helper to initialize and verify the database schema."""

import argparse
from sqlalchemy import inspect

from src.config import settings
from src.db.session import engine, init_db


def main() -> None:
    parser = argparse.ArgumentParser(description="Manage Resume Intelligence database.")
    parser.add_argument(
        "command",
        choices=["init", "status"],
        help="Initialize tables ('init') or print active backend and tables ('status').",
    )
    args = parser.parse_args()

    if args.command == "init":
        init_db(engine)
        print(f"Initialized database schema at: {settings.effective_database_url}")
    elif args.command == "status":
        inspector = inspect(engine)
        tables = inspector.get_table_names()
        print(f"Database URL: {settings.effective_database_url}")
        print(f"Tables ({len(tables)}): {', '.join(tables) if tables else 'none'}")


if __name__ == "__main__":
    main()
