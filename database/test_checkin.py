
from database_manager import check_in_ticket, get_connection

# Use an existing VALID ticket
ticket_code = "CC4412CC5AF0"

try:
    result = check_in_ticket(ticket_code)

    if result:
        print("Check-in successful!")

except ValueError as error:
    print("Check-in failed:", error)


# Display ticket details
connection = get_connection()

try:
    ticket = connection.execute("""
        SELECT ticket_code, status, checked_in_at
        FROM Tickets
        WHERE ticket_code = ?
    """, (ticket_code,)).fetchone()

    print("\nTicket Details:")
    print(dict(ticket))

finally:
    connection.close()
