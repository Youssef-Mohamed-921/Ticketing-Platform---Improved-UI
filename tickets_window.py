"""
tickets_window.py — Ticket management page (redesigned).

Event banner with live counters, filter chips, search, a zebra-striped
status-colored table, redesigned dialogs and keyboard shortcuts.
"""

import tkinter as tk
from tkinter import messagebox, ttk

import theme as T
from theme import f, flat_button, ghost_button
import widgets as W
from widgets import (Card, DataTable, Field, SearchEntry, status_badge,
                     Badge, hint_row, icon_canvas, center_over)

from database.database_manager import (
    get_tickets, get_ticket_details, get_events, get_event_report,
    add_attendee, add_ticket, cancel_ticket, check_in_ticket,
)

FILTERS = (
    ("All Tickets", None),
    ("Valid", "VALID"),
    ("Used", "USED"),
    ("Cancelled", "CANCELLED"),
)


# ==============================================================
# Add-ticket dialog
# ==============================================================

class BuyTicketForm(tk.Toplevel):
    def __init__(self, parent, event_id, event_title, on_sold):
        super().__init__(parent)
        self.event_id = event_id
        self.on_sold = on_sold

        self.title("Buy New Ticket")
        self.configure(bg=T.BG)
        self.resizable(False, False)
        self.transient(parent.winfo_toplevel())

        band = tk.Frame(self, bg=T.NAVY_900)
        band.pack(fill="x")
        tk.Label(band, text="New Ticket", font=f("h1"), bg=T.NAVY_900,
                 fg="#ffffff", anchor="w").pack(fill="x", padx=24,
                                                pady=(18, 2))
        tk.Label(band, text=f"Event: {event_title}", font=f("small"),
                 bg=T.NAVY_900, fg=T.ACCENT_SOFT, anchor="w").pack(
            fill="x", padx=24, pady=(0, 16))

        card = Card(self, padding=20)
        card.pack(fill="both", expand=True, padx=18, pady=16)

        self.f_name = Field(card, "Attendee Full Name *")
        self.f_name.pack(fill="x", pady=(0, 8))
        self.f_email = Field(card, "Email *", hint="Used as unique attendee ID")
        self.f_email.pack(fill="x", pady=(0, 12))

        tk.Label(card, text="TICKET TYPE", font=f("tiny"), bg=T.SURFACE,
                 fg=T.FAINT, anchor="w").pack(fill="x")

        types = tk.Frame(card, bg=T.SURFACE)
        types.pack(fill="x", pady=(6, 0))
        self.type_var = tk.StringVar(value="GENERAL")

        def type_chip(text, value, color, tint):
            chip = tk.Radiobutton(types, text=text, variable=self.type_var,
                                  value=value, font=f("body_b"), fg=color,
                                  bg=tint, activebackground=tint,
                                  activeforeground=color, selectcolor="#ffffff",
                                  relief="solid", bd=1, cursor="hand2",
                                  padx=16, pady=8)
            chip.pack(side="left", padx=(0, 10))
            return chip

        type_chip("General", "GENERAL", T.BLUE_D, T.BLUE_SOFT)
        type_chip("VIP", "VIP", T.PURPLE_D, T.PURPLE_T)

        buttons = tk.Frame(self, bg=T.BG)
        buttons.pack(fill="x", padx=18, pady=(0, 18))
        ghost_button(buttons, "Cancel", self.destroy).pack(side="right",
                                                           padx=(8, 0))
        flat_button(buttons, "Buy Ticket", self.save, bg=T.GREEN,
                    hover=T.GREEN_D, padx=24).pack(side="right")

        self.geometry("")
        center_over(self, parent.winfo_toplevel(), y_ratio=0.22)
        self.f_name.focus()
        self.bind("<Return>", lambda e: self.save())
        self.bind("<Escape>", lambda e: self.destroy())

    def save(self):
        self.f_name.set_error("")
        self.f_email.set_error("")

        full_name = self.f_name.get()
        email = self.f_email.get()

        if not full_name:
            self.f_name.set_error("Full name is required.")
            self.f_name.focus()
            return
        if not email or "@" not in email:
            self.f_email.set_error("A valid email is required.")
            self.f_email.focus()
            return

        try:
            attendee_id = add_attendee(full_name, email)
            ticket_id = add_ticket(self.event_id, attendee_id,
                                   self.type_var.get())
            messagebox.showinfo(
                "Success",
                f"Ticket created successfully!\nTicket ID: {ticket_id}",
                parent=self)
            self.on_sold()
            self.destroy()
        except Exception as error:
            messagebox.showerror("Error", str(error), parent=self)


# ==============================================================
# Ticket-details dialog
# ==============================================================

def show_ticket_details(parent, ticket_id):
    try:
        ticket = get_ticket_details(ticket_id)
    except Exception as error:
        messagebox.showerror("Error", str(error), parent=parent)
        return

    win = tk.Toplevel(parent)
    win.title(f"Ticket #{ticket['ticket_id']}")
    win.configure(bg=T.BG)
    win.resizable(False, False)
    win.transient(parent.winfo_toplevel())

    band = tk.Frame(win, bg=T.NAVY_900)
    band.pack(fill="x")
    head = tk.Frame(band, bg=T.NAVY_900)
    head.pack(fill="x", padx=24, pady=18)

    left = tk.Frame(head, bg=T.NAVY_900)
    left.pack(side="left")
    tk.Label(left, text="Ticket Details", font=f("h1"), bg=T.NAVY_900,
             fg="#ffffff", anchor="w").pack(fill="x")
    tk.Label(left, text=f"ID {ticket['ticket_id']} · {ticket['ticket_type']}",
             font=f("small"), bg=T.NAVY_900, fg=T.ACCENT_SOFT,
             anchor="w").pack(fill="x", pady=(2, 0))
    status_badge(head, ticket["status"]).pack(side="right")

    code_card = Card(win, padding=14)
    code_card.pack(fill="x", padx=18, pady=(16, 4))
    tk.Label(code_card, text="TICKET CODE", font=f("tiny"), bg=T.SURFACE,
             fg=T.FAINT, anchor="w").pack(fill="x")
    tk.Label(code_card, text=ticket["ticket_code"],
             font=("Arial", 16, "bold"),
             bg=T.SURFACE, fg=T.NAVY_900, anchor="w").pack(fill="x",
                                                           pady=(2, 0))

    body = tk.Frame(win, bg=T.BG)
    body.pack(fill="both", expand=True, padx=18, pady=4)
    body.columnconfigure(0, weight=1)
    body.columnconfigure(1, weight=1)

    def info_card(column, title, rows):
        card = Card(body, padding=14)
        card.grid(row=0, column=column, sticky="nsew",
                  padx=(0, 5) if column == 0 else (5, 0))
        tk.Label(card, text=title.upper(), font=f("tiny"), bg=T.SURFACE,
                 fg=T.FAINT, anchor="w").pack(fill="x", pady=(0, 6))
        for caption, value in rows:
            line = tk.Frame(card, bg=T.SURFACE)
            line.pack(fill="x", pady=3)
            tk.Label(line, text=caption, font=f("small"), bg=T.SURFACE,
                     fg=T.MUTED, width=13, anchor="w").pack(side="left")
            tk.Label(line, text=str(value), font=f("small_b"),
                     bg=T.SURFACE, fg=T.TEXT_2, anchor="w",
                     wraplength=220, justify="left").pack(side="left",
                                                          fill="x",
                                                          expand=True)

    info_card(0, "Attendee", (
        ("Name", ticket["full_name"]),
        ("Email", ticket["email"]),
    ))
    info_card(1, "Event", (
        ("Name", ticket["event_title"]),
        ("Venue", ticket["venue"]),
        ("Date", ticket["start_at"]),
    ))

    pricing = Card(win, padding=14)
    pricing.pack(fill="x", padx=18, pady=4)
    tk.Label(pricing, text="PRICING", font=f("tiny"), bg=T.SURFACE,
             fg=T.FAINT, anchor="w").pack(fill="x", pady=(0, 6))
    price_box = tk.Frame(pricing, bg=T.SURFACE)
    price_box.pack(fill="x")
    for i in range(4):
        price_box.columnconfigure(i, weight=1, uniform="pr")

    cells = (
        ("TYPE", ticket["ticket_type"], T.PURPLE),
        ("BASE", T.money(ticket["base_price_cents"]), T.TEXT),
        ("DISCOUNT", f"{ticket['discount_percent']}%"
         + (" (early bird)" if ticket["is_early_bird"] else ""), T.ORANGE),
        ("FINAL", T.money(ticket["final_price_cents"]), T.GREEN_D),
    )
    for i, (caption, value, color) in enumerate(cells):
        cell = tk.Frame(price_box, bg=T.SURFACE)
        cell.grid(row=0, column=i, sticky="ew")
        tk.Label(cell, text=caption, font=f("tiny"), bg=T.SURFACE,
                 fg=T.FAINT, anchor="w").pack(fill="x")
        tk.Label(cell, text=str(value), font=f("body_b"), bg=T.SURFACE,
                 fg=color, anchor="w", wraplength=130, justify="left").pack(
            fill="x")

    stamps = Card(win, padding=14)
    stamps.pack(fill="x", padx=18, pady=4)
    tk.Label(stamps, text="TIMELINE", font=f("tiny"), bg=T.SURFACE,
             fg=T.FAINT, anchor="w").pack(fill="x", pady=(0, 6))
    for caption, value in (
        ("Purchased At", ticket["purchased_at"]),
        ("Checked In At", ticket["checked_in_at"] or "Not checked in yet"),
        ("Cancelled At", ticket["cancelled_at"] or "—"),
    ):
        line = tk.Frame(stamps, bg=T.SURFACE)
        line.pack(fill="x", pady=3)
        tk.Label(line, text=caption, font=f("small"), bg=T.SURFACE,
                 fg=T.MUTED, width=14, anchor="w").pack(side="left")
        tk.Label(line, text=str(value), font=f("small_b"), bg=T.SURFACE,
                 fg=T.TEXT_2, anchor="w").pack(side="left")

    flat_button(win, "Close", win.destroy, bg=T.BLUE, hover=T.BLUE_D,
                padx=28).pack(pady=(10, 16))

    win.update_idletasks()
    center_over(win, parent.winfo_toplevel(), y_ratio=0.18)


# ==============================================================
# Page
# ==============================================================

def build_tickets_view(parent, app):
    event_id = app.selected_event_id
    view = tk.Frame(parent, bg=T.BG)
    view.pack(fill="both", expand=True)

    # ---- Event banner ---------------------------------------
    events = get_events()
    event = next((e for e in events if e["event_id"] == event_id), None)
    event_title = event["title"] if event else "Unknown Event"

    app.set_header("Ticket Management",
                   f"{event_title} · {event['venue'] if event else ''}")

    banner = tk.Frame(view, bg=T.SURFACE,
                      highlightbackground=T.BORDER, highlightthickness=1)
    banner.pack(fill="x", padx=24, pady=(20, 12))

    accent = tk.Frame(banner, bg=T.BLUE, width=4)
    accent.pack(side="left", fill="y")

    banner_left = tk.Frame(banner, bg=T.SURFACE)
    banner_left.pack(side="left", fill="both", expand=True, padx=18, pady=14)

    tk.Label(banner_left, text="CURRENT EVENT", font=f("tiny"),
             bg=T.SURFACE, fg=T.FAINT, anchor="w").pack(fill="x")
    tk.Label(banner_left, text=event_title, font=f("h1"), bg=T.SURFACE,
             fg=T.TEXT, anchor="w").pack(fill="x", pady=(2, 0))
    tk.Label(banner_left,
             text=f"ID {event_id}   ·   {event['venue'] if event else '—'}"
                  f"   ·   {event['start_at'] if event else '—'}",
             font=f("small"), bg=T.SURFACE, fg=T.MUTED,
             anchor="w").pack(fill="x", pady=(3, 0))

    banner_right = tk.Frame(banner, bg=T.SURFACE)
    banner_right.pack(side="right", padx=18, pady=14)

    chips = {}

    def chip(key, label, fg, bg):
        box = tk.Frame(banner_right, bg=bg)
        box.pack(side="left", padx=(8, 0))
        value = tk.Label(box, text="0", font=f("h1"), bg=bg, fg=fg)
        value.pack(anchor="e")
        tk.Label(box, text=label.upper(), font=f("tiny"), bg=bg, fg=fg
                 ).pack(anchor="e")
        chips[key] = value

    chip("valid", "Valid", T.GREEN_D, T.GREEN_SOFT)
    chip("used", "Used", T.BLUE_D, T.BLUE_SOFT)
    chip("cancelled", "Cancelled", T.RED_D, T.RED_SOFT)
    chip("revenue", "Revenue", T.GREEN_D, T.GREEN_T)

    # ---- Filter chips + search ------------------------------
    toolbar = tk.Frame(view, bg=T.BG)
    toolbar.pack(fill="x", padx=24, pady=(0, 10))

    selected_status = {"value": None}

    filter_box = tk.Frame(toolbar, bg=T.BG)
    filter_box.pack(side="left")

    filter_buttons = {}

    def apply_filter(value):
        selected_status["value"] = value
        for key, button in filter_buttons.items():
            active = key == value
            spec = next((s for s in FILTERS if s[1] == key), FILTERS[0])
            if active:
                if key is None:
                    button.config(bg=T.NAVY_900, fg="#ffffff")
                else:
                    colors = T.STATUS[key]
                    button.config(bg=colors["chip"], fg=colors["fg"])
            else:
                button.config(bg=T.SURFACE, fg=T.MUTED)
        load_tickets()

    for label, value in FILTERS:
        button = tk.Button(filter_box, text=f"{label}  0", font=f("body_b"),
                           bg=T.SURFACE, fg=T.MUTED, relief="solid", bd=1,
                           cursor="hand2", padx=14, pady=8,
                           activebackground=T.BG, activeforeground=T.TEXT_2,
                           command=lambda v=value: apply_filter(v))
        button.pack(side="left", padx=(0, 8))
        filter_buttons[value] = button

    search_frame = tk.Frame(toolbar, bg=T.BG)
    search_frame.pack(side="right")

    # ---- Table ----------------------------------------------
    table_card = Card(view, padding=6)
    table_card.pack(fill="both", expand=True, padx=24, pady=(0, 8))

    columns = ("ticket_id", "ticket_code", "attendee_id", "ticket_type",
               "status", "base_price", "discount", "final_price")

    table = DataTable(
        table_card, columns,
        headings=("ID", "Ticket Code", "Attendee", "Type", "Status",
                  "Base Price", "Discount", "Final Price"),
        widths={"ticket_id": 45, "ticket_code": 150, "attendee_id": 90,
                "ticket_type": 80, "status": 100, "base_price": 95,
                "discount": 130, "final_price": 95},
        anchors={c: "center" for c in columns},
        height=11,
        on_double=lambda: open_details(),
    )
    table.pack_table()

    def ticket_row_values(ticket):
        return (
            ticket["ticket_id"],
            ticket["ticket_code"],
            ticket["attendee_id"],
            ticket["ticket_type"],
            ticket["status"],
            T.money(ticket["base_price_cents"]),
            (f"{ticket['discount_percent']}% early-bird"
             if ticket["is_early_bird"] else f"{ticket['discount_percent']}%"),
            T.money(ticket["final_price_cents"]),
        )

    def load_tickets():
        table.clear()
        tickets = get_tickets(event_id)

        counts = {"VALID": 0, "USED": 0, "CANCELLED": 0}
        shown = 0

        for ticket in tickets:
            status = ticket["status"]
            if status in counts:
                counts[status] += 1
            if selected_status["value"] is not None and \
                    status != selected_status["value"]:
                continue
            table.add_zebra(ticket_row_values(ticket), status=status)
            shown += 1

        chips["valid"].config(text=str(counts["VALID"]))
        chips["used"].config(text=str(counts["USED"]))
        chips["cancelled"].config(text=str(counts["CANCELLED"]))

        filter_buttons[None].config(text=f"All Tickets  {len(tickets)}")
        for status, count in counts.items():
            filter_buttons[status].config(text=f"{status.title()}  {count}")

        try:
            report = get_event_report(event_id)
            chips["revenue"].config(text=T.money(report["revenue_cents"]))
        except Exception:
            chips["revenue"].config(text="$0.00")

    def search_tickets():
        term = search_entry.text()
        if not term:
            load_tickets()
            return

        table.clear()
        search_code = term.upper()
        found = False
        for ticket in get_tickets(event_id):
            if search_code in ticket["ticket_code"].upper():
                table.add_zebra(ticket_row_values(ticket), status=ticket["status"])
                found = True
        if not found:
            messagebox.showinfo("Search", "No matching ticket found.")

    search_entry = SearchEntry(search_frame, "Search ticket code...",
                               width=24, on_return=search_tickets)
    search_entry.pack(side="left", padx=(0, 8))
    ghost_button(search_frame, "Show All", lambda: (search_entry.clear(),
                                                    load_tickets())).pack(
        side="left")

    # ---- Actions --------------------------------------------
    actions = tk.Frame(view, bg=T.BG)
    actions.pack(fill="x", padx=24, pady=(0, 16))

    hint = tk.Frame(actions, bg=T.BG)
    hint.pack(side="right")
    hint_row(hint, "Double-click a row for full details").pack(side="right")

    def selected_ticket():
        values = table.selected_values()
        if not values:
            messagebox.showwarning("Warning",
                                   "Please select a ticket from the table first.")
            return None
        return values

    def open_add_form():
        BuyTicketForm(view, event_id, event_title, load_tickets)

    def cancel_selected():
        values = selected_ticket()
        if not values:
            return
        ticket_id, code = values[0], values[1]
        if not messagebox.askyesno("Confirm Cancellation",
                                   f"Cancel ticket {code} (ID {ticket_id})?"):
            return
        try:
            cancel_ticket(ticket_id)
            messagebox.showinfo("Success", "Ticket cancelled successfully.")
            load_tickets()
        except Exception as error:
            messagebox.showerror("Error", str(error))

    def check_in_selected():
        values = selected_ticket()
        if not values:
            return
        ticket_code = values[1]
        try:
            check_in_ticket(ticket_code)
            messagebox.showinfo("Success", "Ticket checked in successfully!")
            load_tickets()
        except Exception as error:
            messagebox.showerror("Check-in Error", str(error))

    def open_details():
        values = table.selected_values()
        if not values:
            messagebox.showwarning("Warning",
                                   "Please select a ticket from the table first.")
            return
        show_ticket_details(view, values[0])

    flat_button(actions, "+ New Ticket", open_add_form, bg=T.BLUE,
                hover=T.BLUE_D).pack(side="left", padx=(0, 8))
    flat_button(actions, "Check In", check_in_selected, bg=T.GREEN,
                hover=T.GREEN_D).pack(side="left", padx=(0, 8))
    ghost_button(actions, "Cancel Ticket", cancel_selected,
                 fg=T.RED_D).pack(side="left", padx=(0, 8))
    ghost_button(actions, "Details", open_details).pack(side="left")

    apply_filter(None)

    app.set_page_actions(refresh=load_tickets, new=open_add_form,
                         delete=cancel_selected)
