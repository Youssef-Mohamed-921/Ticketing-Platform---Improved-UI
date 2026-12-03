
import sqlite3
from pathlib import Path

# Get the current folder
BASE_DIR = Path(__file__).resolve().parent

# Database file location
DB_PATH = BASE_DIR / "event_ticketing.db"

# SQL schema file
SCHEMA_PATH = BASE_DIR / "schema.sql"


def create_database():

    try:
        # Connect to database
        connection = sqlite3.connect(DB_PATH)

        # Enable foreign keys
        connection.execute("PRAGMA foreign_keys = ON")

        # Read SQL file
        with open(SCHEMA_PATH, "r", encoding="utf-8") as file:
            schema = file.read()

        # Create tables
        connection.executescript(schema)

        # Display created tables
        cursor = connection.cursor()

        cursor.execute("""
            SELECT name
            FROM sqlite_master
            WHERE type = 'table'
            AND name NOT LIKE 'sqlite_%'
        """)

        tables = cursor.fetchall()

        print("Database created successfully!")
        print("\nCreated tables:")

        for table in tables:
            print("-", table[0])

        # Check foreign keys
        cursor.execute("PRAGMA foreign_key_list(Tickets)")

        print("\nForeign keys:")
        for foreign_key in cursor.fetchall():
            print(foreign_key)

        connection.close()

    except sqlite3.Error as error:
        print("Database error:", error)

    except FileNotFoundError as error:
        print("File not found:", error)


if __name__ == "__main__":
    create_database()
