
from database_manager import add_event, get_events, add_attendee

events = get_events()

existing_event = next(
    (event for event in events if
     event["title"] == "Music Festival"
     and event["venue"] == "Cairo"
     and event["start_at"] == "2027-02-20 18:00:00"),
    None
)

if existing_event:
    event_id = existing_event["event_id"]
    print("Event already exists. Using existing event.")
else:
    event_id = add_event(
        title="Music Festival",
        venue="Cairo",
        start_at="2027-02-20 18:00:00",
        capacity=500,
        vip_capacity=50,
        general_price_cents=2000,
        vip_price_cents=5000
    )
    print("Event added successfully!")

print("Event ID:", event_id)

events = get_events()

print("\nAll Events:")
for event in events:
    print(
        event["event_id"],
        event["title"],
        event["venue"],
        event["capacity"],
        f"${event['general_price_cents'] / 100:.2f}"
    )


from database_manager import get_connection

connection = get_connection()

try:
    attendee = connection.execute("""
        SELECT attendee_id
        FROM Attendees
        WHERE email = ?
    """, ("yossef@example.com",)).fetchone()

    if attendee:
        attendee_id = attendee["attendee_id"]
        print("Attendee already exists.")
    else:
        attendee_id = add_attendee(
            "Yossef Mohamed",
            "yossef@example.com"
        )
        print("Attendee added successfully!")

finally:
    connection.close()

print("Attendee ID:", attendee_id)