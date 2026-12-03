
from database_manager import add_ticket, get_connection

# Test ticket creation
ticket_id = add_ticket(
    event_id=2,
    attendee_id=2,
    ticket_type="GENERAL"
)

print("Ticket created successfully!")
print("Ticket ID:", ticket_id)

# Retrieve the created ticket
connection = get_connection()

try:
    ticket = connection.execute("""
        SELECT *
        FROM Tickets
        WHERE ticket_id = ?
    """, (ticket_id,)).fetchone()

    print("\nTicket Details:")
    for key, value in dict(ticket).items():
        print(f"{key}: {value}")

finally:
    connection.close()

from database_manager import get_tickets

tickets = get_tickets(2)

print("\nAll Event Tickets:")

for ticket in tickets:
    print(
        ticket["ticket_id"],
        ticket["ticket_code"],
        ticket["ticket_type"],
        ticket["status"],
        f"${ticket['final_price_cents'] / 100:.2f}"
    )


from database_manager import add_ticket, get_tickets

# Test VIP ticket
vip_ticket_id = add_ticket(
    event_id=2,
    attendee_id=2,
    ticket_type="VIP"
)

print("\nVIP Ticket Created!")
print("VIP Ticket ID:", vip_ticket_id)

# Display all tickets
tickets = get_tickets(2)

print("\nAll Event Tickets:")

for ticket in tickets:
    print(
        ticket["ticket_id"],
        ticket["ticket_type"],
        ticket["status"],
        f"${ticket['final_price_cents'] / 100:.2f}"
    )

from database_manager import cancel_ticket

# Cancel ticket number 3
result = cancel_ticket(3)

if result:
    print("Ticket cancelled successfully!")

# Check updated ticket
tickets = get_tickets(2)

for ticket in tickets:
    print(
        ticket["ticket_id"],
        ticket["status"],
        ticket["cancelled_at"]
    )

