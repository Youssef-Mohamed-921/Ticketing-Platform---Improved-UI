
import sqlite3
from pathlib import Path

'''Deletion Part'''

BASE_DIR = Path(__file__).resolve().parent
DB_PATH = BASE_DIR / "event_ticketing.db"

connection = sqlite3.connect(DB_PATH)
connection.execute("PRAGMA foreign_keys = ON")

try:
    cursor = connection.cursor()

    # Delete dependent records first
    cursor.execute("DELETE FROM Tickets")
    cursor.execute("DELETE FROM Events")
    cursor.execute("DELETE FROM Attendees")

    # Reset auto-increment counters
    cursor.execute("DELETE FROM sqlite_sequence WHERE name IN ('Events', 'Attendees', 'Tickets')")

    connection.commit()
    print("Old data deleted successfully!")

except sqlite3.Error as error:
    connection.rollback()
    print("Database error:", error)

finally:
    connection.close()
