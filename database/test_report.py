
from database_manager import get_event_report

event_id = 2

try:
    report = get_event_report(event_id)

    print("EVENT REPORT")
    print("=" * 35)

    print("Event:", report["title"])
    print("Total Capacity:", report["capacity"])
    print("Total Tickets Issued:", report["total_issued"])
    print("Valid Tickets:", report["valid_tickets"])
    print("Used Tickets:", report["used_tickets"])
    print("Cancelled Tickets:", report["cancelled_tickets"])
    print("Remaining Tickets:", report["remaining_tickets"])
    print(f"Total Revenue: ${report['revenue_usd']:.2f}")

    print("\nTICKET TYPE REPORT")
    print("=" * 35)

    for ticket_type in ("GENERAL", "VIP"):
        data = report["ticket_types"].get(ticket_type, {})

        print(f"\n{ticket_type}")
        print("-" * 25)

        print("Total Issued:", data.get("total_issued", 0))
        print("Valid:", data.get("valid_tickets", 0))
        print("Used:", data.get("used_tickets", 0))
        print("Cancelled:", data.get("cancelled_tickets", 0))

        remaining_key = f"{ticket_type}_REMAINING"
        print(
            "Remaining:",
            report["ticket_types"][remaining_key]
        )

        revenue = data.get("revenue_cents", 0) / 100
        print(f"Revenue: ${revenue:.2f}")

except ValueError as error:
    print("Error:", error)
