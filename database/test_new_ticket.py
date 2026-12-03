
from database_manager import add_ticket

event_id = 2
attendee_id = 2

try:
    ticket_id = add_ticket(
        event_id,
        attendee_id,
        "GENERAL"
    )

    print("New ticket created successfully!")
    print("Ticket ID:", ticket_id)

except Exception as error:
    print("Error:", error)
