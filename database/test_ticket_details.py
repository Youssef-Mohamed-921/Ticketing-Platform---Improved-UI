
from database_manager import get_ticket_details

ticket = get_ticket_details(4)

for key, value in ticket.items():
    print(f"{key}: {value}")
