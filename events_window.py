"""
events_window.py — Events management page (redesigned).

Includes a stats strip, live search, a zebra-striped table and
redesigned Add / Edit dialogs with inline validation hints.
"""

import tkinter as tk
from tkinter import messagebox

import theme as T
from theme import f, flat_button, ghost_button
import widgets as W
from widgets import (Card, DataTable, Field, SearchEntry, icon_canvas,
                     hint_row, center_over)

from database.database_manager import get_events, add_event, update_event, delete_event


# ==============================================================
# Dialogs
# ==============================================================

class EventForm(tk.Toplevel):
    """Shared Add / Edit event dialog (redesigned)."""

    def __init__(self, parent, table, event_data=None):
        super().__init__(parent)
        is_edit = event_data is not None
        self.table = table
        self.event_data = event_data

        self.title("Edit Event" if is_edit else "New Event")
        self.configure(bg=T.BG)
        self.resizable(False, False)
        self.transient(parent.winfo_toplevel())

        # Header band
        band = tk.Frame(self, bg=T.NAVY_900)
        band.pack(fill="x")
        tk.Label(band, text=("Edit Event  ·  #" if is_edit else "Create ") +
                 (str(event_data["event_id"]) if is_edit else "New Event"),
                 font=f("h1"), bg=T.NAVY_900, fg="#ffffff",
                 anchor="w").pack(fill="x", padx=24, pady=(18, 2))
        tk.Label(band, text="Fields marked * are required",
                 font=f("small"), bg=T.NAVY_900, fg=T.ACCENT_SOFT,
                 anchor="w").pack(fill="x", padx=24, pady=(0, 16))

        card = Card(self, padding=20)
        card.pack(fill="both", expand=True, padx=18, pady=16)

        prefill = event_data if is_edit else None

        self.f_title = Field(card, "Event Name *")
        self.f_title.pack(fill="x", pady=(0, 8))
        self.f_venue = Field(card, "Venue *")
        self.f_venue.pack(fill="x", pady=(0, 8))
        self.f_date = Field(card, "Start Date *",
                            hint="Format: YYYY-MM-DD HH:MM:SS")
        self.f_date.pack(fill="x", pady=(0, 8))

        numbers = tk.Frame(card, bg=T.SURFACE)
        numbers.pack(fill="x", pady=(0, 8))
        numbers.columnconfigure(0, weight=1)
        numbers.columnconfigure(1, weight=1)

        capacity_value = str(prefill["capacity"]) if prefill else ""
        vip_value = str(prefill["vip_capacity"]) if prefill else "0"
        self.f_capacity = Field(numbers, "Total Capacity *",
                                prefill=capacity_value, width=12)
        self.f_capacity.grid(row=0, column=0, sticky="ew", padx=(0, 10))
        self.f_vip = Field(numbers, "VIP Capacity *", prefill=vip_value,
                           width=12, hint="max 10% of total capacity")
        self.f_vip.grid(row=0, column=1, sticky="ew", padx=(10, 0))

        prices = tk.Frame(card, bg=T.SURFACE)
        prices.pack(fill="x")
        prices.columnconfigure(0, weight=1)
        prices.columnconfigure(1, weight=1)

        general_price = f"{prefill['general_price_cents'] / 100:.2f}" if prefill else ""
        vip_price = f"{prefill['vip_price_cents'] / 100:.2f}" if prefill else ""
        self.f_general_price = Field(prices, "General Price ($) *",
                                     prefill=general_price, width=12)
        self.f_general_price.grid(row=0, column=0, sticky="ew", padx=(0, 10))
        self.f_vip_price = Field(prices, "VIP Price ($) *",
                                 prefill=vip_price, width=12)
        self.f_vip_price.grid(row=0, column=1, sticky="ew", padx=(10, 0))

        # Buttons
        buttons = tk.Frame(self, bg=T.BG)
        buttons.pack(fill="x", padx=18, pady=(0, 18))

        ghost_button(buttons, "Cancel", self.destroy).pack(side="right",
                                                           padx=(8, 0))
        save_text = "Save Changes" if is_edit else "Create Event"
        save_color = T.AMBER if is_edit else T.BLUE
        save_hover = T.AMBER_D if is_edit else T.BLUE_D
        flat_button(buttons, save_text, self.save, bg=save_color,
                    hover=save_hover, padx=24).pack(side="right")

        if is_edit:
            self.f_title.entry.insert(0, prefill["title"])
            self.f_venue.entry.insert(0, prefill["venue"])
            self.f_date.entry.insert(0, prefill["start_at"])

        self.geometry("")
        center_over(self, parent.winfo_toplevel())
        self.f_title.focus()
        self.bind("<Return>", lambda e: self.save())
        self.bind("<Escape>", lambda e: self.destroy())

    # -------------------------------------------------- save
    def save(self):
        for field in (self.f_title, self.f_venue, self.f_date,
                      self.f_capacity, self.f_vip,
                      self.f_general_price, self.f_vip_price):
            field.set_error("")

        try:
            title = self.f_title.get()
            venue = self.f_venue.get()
            start_at = self.f_date.get()

            if not title:
                self.f_title.set_error("Event name is required.")
                self.f_title.focus()
                return
            if not venue:
                self.f_venue.set_error("Venue is required.")
                self.f_venue.focus()
                return
            if not start_at:
                self.f_date.set_error("Start date is required.")
                self.f_date.focus()
                return

            try:
                capacity = int(self.f_capacity.get() or "0")
            except ValueError:
                self.f_capacity.set_error("Whole number only.")
                self.f_capacity.focus()
                return

            try:
                vip_capacity = int(self.f_vip.get() or "0")
            except ValueError:
                self.f_vip.set_error("Whole number only.")
                self.f_vip.focus()
                return

            try:
                general_price = float(self.f_general_price.get() or "-1")
                vip_price = float(self.f_vip_price.get() or "-1")
            except ValueError:
                self.f_general_price.set_error("Numbers only, e.g. 49.99")
                self.f_general_price.focus()
                return

            if capacity <= 0:
                self.f_capacity.set_error("Must be greater than zero.")
                self.f_capacity.focus()
                return

            if vip_capacity < 0 or vip_capacity * 10 > capacity:
                self.f_vip.set_error("Must be 0–10% of total capacity.")
                self.f_vip.focus()
                return

            if general_price < 0 or vip_price < 0:
                bad = self.f_general_price if general_price < 0 else self.f_vip_price
                bad.set_error("Price cannot be negative.")
                bad.focus()
                return

            general_cents = round(general_price * 100)
            vip_cents = round(vip_price * 100)

            if self.event_data is None:
                add_event(title, venue, start_at, capacity, vip_capacity,
                          general_cents, vip_cents)
                message = "Event created successfully."
            else:
                update_event(self.event_data["event_id"], title, venue,
                             start_at, capacity, vip_capacity,
                             general_cents, vip_cents)
                message = "Event updated successfully."

            messagebox.showinfo("Success", message, parent=self)
            if self.table.winfo_exists():
                load_events(self.table)
            self.destroy()

        except ValueError as error:
            messagebox.showerror("Invalid Data", str(error), parent=self)
        except Exception as error:
            messagebox.showerror("Database Error", str(error), parent=self)


# ==============================================================
# Table loading
# ==============================================================

def load_events(events_table, search_term=""):
    events_table.clear()
    search = search_term.lower()

    for event in get_events():
        if search and search not in event["title"].lower() \
                and search not in event["venue"].lower():
            continue
        events_table.add_zebra((
            event["event_id"],
            event["title"],
            event["venue"],
            event["start_at"],
            f"{event['capacity'] - event['vip_capacity']} + {event['vip_capacity']}",
            T.money(event["general_price_cents"]),
            T.money(event["vip_price_cents"]),
        ))


# ==============================================================
# Page
# ==============================================================

def build_events_view(parent, app):
    view = tk.Frame(parent, bg=T.BG)
    view.pack(fill="both", expand=True)

    # ---- Stats strip ----------------------------------------
    strip = tk.Frame(view, bg=T.BG)
    strip.pack(fill="x", padx=24, pady=(20, 10))
    for i in range(3):
        strip.columnconfigure(i, weight=1, uniform="ev")

    stats = {"events": 0, "seats": 0, "vip": 0}
    try:
        events = get_events()
        stats["events"] = len(events)
        stats["seats"] = sum(e["capacity"] for e in events)
        stats["vip"] = sum(e["vip_capacity"] for e in events)
    except Exception as error:
        messagebox.showerror("Loading Error", str(error))

    def mini_card(text, value, color):
        card = tk.Frame(strip, bg=T.SURFACE, padx=16, pady=12,
                        highlightbackground=T.BORDER, highlightthickness=1)
        chip = icon_canvas(card, 26, T.SURFACE)
        W.rounded(chip, 1, 1, 25, 25, r=7, fill=T.lighten(color, 0.85), outline="")
        chip.create_text(13, 14, text=text[0], font=("Arial", 11, "bold"),
                         fill=color)
        chip.pack(side="left")
        box = tk.Frame(card, bg=T.SURFACE)
        box.pack(side="left", padx=(12, 0))
        tk.Label(box, text=str(value), font=f("h1"), bg=T.SURFACE,
                 fg=color, anchor="w").pack(fill="x")
        tk.Label(box, text=text, font=f("small_b"), bg=T.SURFACE,
                 fg=T.MUTED, anchor="w").pack(fill="x")
        return card

    mini_card("Total Events", stats["events"], T.BLUE).grid(
        row=0, column=0, sticky="ew", padx=(0, 8))
    mini_card("Total Seats", f"{stats['seats']:,}", T.GREEN).grid(
        row=0, column=1, sticky="ew", padx=8)
    mini_card("VIP Seats", stats["vip"], T.PURPLE).grid(
        row=0, column=2, sticky="ew", padx=(8, 0))

    # ---- Toolbar --------------------------------------------
    toolbar = tk.Frame(view, bg=T.BG)
    toolbar.pack(fill="x", padx=24, pady=(0, 10))

    title_box = tk.Frame(toolbar, bg=T.BG)
    title_box.pack(side="left")
    tk.Label(title_box, text="All Events", font=f("h1"), bg=T.BG,
             fg=T.TEXT, anchor="w").pack(fill="x")
    hint_row(title_box, "Double-click a row to edit").pack(fill="x")

    right = tk.Frame(toolbar, bg=T.BG)
    right.pack(side="right")

    # ---- Table card -----------------------------------------
    table_card = Card(view, padding=6)
    table_card.pack(fill="both", expand=True, padx=24, pady=(0, 8))

    def refresh_table():
        load_events(events_table, search_entry.text())
        count = len(events_table.get_children())
        count_label.config(text=f"{count} shown")

    def on_search():
        refresh_table()

    search_entry = SearchEntry(right, "Search events or venues...",
                               width=22, on_return=on_search)
    search_entry.pack(side="left", padx=(0, 8))

    ghost_button(right, "Show All", lambda: (search_entry.clear(),
                                             refresh_table())).pack(
        side="left", padx=(0, 8))

    def open_add():
        EventForm(view, events_table)

    def open_edit():
        selected = events_table.selected_values()
        if not selected:
            messagebox.showwarning("No Selection",
                                   "Please select an event from the table first.")
            return
        event_id = int(selected[0])
        data = next((e for e in get_events() if e["event_id"] == event_id), None)
        if data is None:
            messagebox.showerror("Error", "Selected event was not found.")
            return
        EventForm(view, events_table, event_data=data)

    def handle_delete():
        selected = events_table.selected_values()
        if not selected:
            messagebox.showwarning("No Selection",
                                   "Please select an event from the table first.")
            return
        event_id = int(selected[0])
        event_title = selected[1]

        confirm = messagebox.askyesno(
            "Confirm Delete Event",
            f"Are you sure you want to delete '{event_title}'?\n\n"
            "WARNING: All tickets sold for this event will also be "
            "permanently deleted!")
        if not confirm:
            return

        try:
            delete_event(event_id)
            messagebox.showinfo("Deleted",
                                f"Event '{event_title}' deleted successfully.")
            refresh_table()
        except Exception as error:
            messagebox.showerror("Delete Error", str(error))

    actions = tk.Frame(toolbar, bg=T.BG)
    actions.pack(side="right")
    flat_button(right, "+ New Event", open_add, bg=T.BLUE,
                hover=T.BLUE_D).pack(side="left", padx=(12, 0))

    count_label = tk.Label(title_box, text="", font=f("tiny"), bg=T.BG,
                           fg=T.FAINT, anchor="w")
    count_label.pack(fill="x")

    columns = ("event_id", "title", "venue", "start_at", "capacity",
               "general_price", "vip_price")
    events_table = DataTable(
        table_card, columns,
        headings=("ID", "Event Name", "Venue", "Date",
                  "Seats (G+V)", "Gen. Price", "VIP Price"),
        widths={"event_id": 45, "title": 240, "venue": 165, "start_at": 150,
                "capacity": 105, "general_price": 100, "vip_price": 90},
        anchors={"event_id": "center", "capacity": "center",
                 "general_price": "center", "vip_price": "center",
                 "start_at": "center"},
        height=12,
        on_double=open_edit,
    )
    events_table.pack_table()

    # secondary action row under the table
    bottom = tk.Frame(view, bg=T.BG)
    bottom.pack(fill="x", padx=24, pady=(0, 14))
    ghost_button(bottom, "Edit Selected", open_edit, fg=T.AMBER_D).pack(
        side="left", padx=(0, 8))
    ghost_button(bottom, "Delete Selected", handle_delete, fg=T.RED_D).pack(
        side="left")

    refresh_table()

    app.set_page_actions(refresh=refresh_table, new=open_add,
                         delete=handle_delete)
