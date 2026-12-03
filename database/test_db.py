
import sqlite3
import uuid
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent
DB_PATH = BASE_DIR / "event_ticketing.db"

connection = sqlite3.connect(DB_PATH)
connection.execute("PRAGMA foreign_keys = ON")

cursor = connection.cursor()

try:

    # 1. Check if event already exists
    cursor.execute("""
        SELECT event_id
        FROM Events
        WHERE title = ?
          AND venue = ?
          AND start_at = ?
    """, (
        "Cairo Tech Night",
        "Cairo",
        "2027-01-15 19:00:00"
    ))

    event = cursor.fetchone()

    if event:
        event_id = event[0]
        print("Event already exists. Using existing event.")

    else:
        cursor.execute("""
            INSERT INTO Events (
                title, venue, start_at, capacity,
                vip_capacity, general_price_cents,
                vip_price_cents
            )
            VALUES (?, ?, ?, ?, ?, ?, ?)
        """, (
            "Cairo Tech Night",
            "Cairo",
            "2027-01-15 19:00:00",
            200,
            20,
            1200,
            2500
        ))

        event_id = cursor.lastrowid
        print("New event created.")

    # 2. Insert an attendee
    '''cursor.execute("""
        INSERT INTO Attendees (full_name, email)
        VALUES (?, ?)
    """, ("Ahmed Ali", "ahmed@test.com"))

    attendee_id = cursor.lastrowid'''   # -> كان بيضيف علطول وبيجيب خطأ التكرار

    # 2. Check if attendee already exists -> لكن هنا بيبحث الاول ثم يضيف
    cursor.execute("""
        SELECT attendee_id
        FROM Attendees
        WHERE email = ?
    """, ("ahmed@test.com",))

    attendee = cursor.fetchone()

    if attendee:
        attendee_id = attendee[0]
        print("Attendee already exists. Using existing record.")

    else:
        cursor.execute("""
            INSERT INTO Attendees (full_name, email)
            VALUES (?, ?)
        """, ("Ahmed Ali", "ahmed@test.com"))

        attendee_id = cursor.lastrowid
        print("New attendee created.")

    # 3. Insert a ticket
    cursor.execute("""
        INSERT INTO Tickets (
            event_id, attendee_id, ticket_code,
            ticket_type, base_price_cents,
            discount_percent, is_early_bird,
            final_price_cents
        )
        VALUES (?, ?, ?, ?, ?, ?, ?, ?)
    """, (
        event_id,
        attendee_id,
        f"TICKET-{uuid.uuid4().hex[:8].upper()}",# بقا عندنا كل مره unique ticket

        "GENERAL",
        1200,
        0,
        0,
        1200
    ))

    connection.commit()

    print("Data inserted successfully!")

    # 4. Display ticket information
    cursor.execute("""
        SELECT
            Tickets.ticket_code,
            Attendees.full_name,
            Events.title,
            Tickets.final_price_cents
        FROM Tickets
        JOIN Attendees
            ON Tickets.attendee_id = Attendees.attendee_id
        JOIN Events
            ON Tickets.event_id = Events.event_id
    """)

    print("\nTicket information:")

    for row in cursor.fetchall():
        print(row)

except sqlite3.IntegrityError as error:
    connection.rollback()
    print("Database constraint error:", error)

except sqlite3.Error as error:
    connection.rollback()
    print("Database error:", error)

finally:
    connection.close()

