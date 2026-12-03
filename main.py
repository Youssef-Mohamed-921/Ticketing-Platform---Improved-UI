"""
main.py — Event Ticketing System (redesigned UI).

Pure tkinter, no external dependencies. The app shell provides a fixed
sidebar, a top header and the page router; each page (dashboard, events,
tickets) is built inside the shared content container.

Keyboard shortcuts (global):
    Ctrl+N   -> create (new event / new ticket, depends on the page)
    F5       -> refresh the current view
    Delete   -> cancel ticket / delete selected event
"""

import tkinter as tk
from tkinter import messagebox, ttk

import theme as T
from theme import f, flat_button, bind_hover
import widgets as W
from widgets import StatCard, MiniBar, ICON_DRAWERS, icon_canvas

from database.database_manager import get_event_report, get_events
from events_window import build_events_view
from tickets_window import build_tickets_view

APP_NAME = "Event Ticketing System"
APP_VERSION = "2.0"


# ==============================================================
# Sidebar navigation item
# ==============================================================

class NavItem(tk.Frame):
    """One clickable row in the sidebar with icon + label + accent bar."""

    def __init__(self, parent, app, key, label, icon, icon_color):
        super().__init__(parent, bg=T.NAVY_900, height=46)
        self.app = app
        self.key = key
        self.active = False

        self.accent = tk.Frame(self, width=3, bg=T.NAVY_900)
        self.accent.pack(side="left", fill="y")

        self.row = tk.Frame(self, bg=T.NAVY_900)
        self.row.pack(side="left", fill="both", expand=True)

        canvas = icon_canvas(self.row, 18, T.NAVY_900)
        ICON_DRAWERS[icon](canvas, 18, icon_color)
        canvas.pack(side="left", padx=(18, 12))

        self.label = tk.Label(self.row, text=label, font=f("body"),
                              bg=T.NAVY_900, fg=T.ACCENT_SOFT)
        self.label.pack(side="left")

        for widget in (self, self.row, canvas, self.label):
            widget.bind("<Button-1>", lambda e: app.navigate(self.key))
            widget.bind("<Enter>", lambda e: self._paint(T.NAVY_800))
            widget.bind("<Leave>", lambda e: self._paint())

        self.pack(fill="x", pady=1)

    def _paint(self, bg=None):
        if self.active and bg is not None:
            return
        bg = bg or (T.NAVY_700 if self.active else T.NAVY_900)
        self.config(bg=bg)
        self.row.config(bg=bg)
        self.label.config(
            bg=bg,
            fg="#ffffff" if self.active else T.ACCENT_SOFT,
            font=f("body_b") if self.active else f("body"),
        )

    def set_active(self, active):
        self.active = active
        self._paint()
        self.accent.config(bg=T.ACCENT if active else T.NAVY_900)


# ==============================================================
# Application shell
# ==============================================================

class TicketingApp:
    def __init__(self, root):
        self.root = root
        self.selected_event_id = None
        self.event_options = {}
        self.refresh_job = None
        self.current_page = None
        self.page_actions = {"refresh": None, "new": None, "delete": None}
        self._clock_job = None

        self._setup_window()
        T.resolve_fonts(root)
        T.apply_ttk_styles(root)

        self._build_shell()
        self._bind_shortcuts()
        self.navigate("dashboard")
        self._tick_clock()

    # ------------------------------------------------ window
    def _setup_window(self):
        self.root.title(f"{APP_NAME} — Dashboard")
        screen_w = self.root.winfo_screenwidth()
        screen_h = self.root.winfo_screenheight()
        width = min(1200, screen_w - 80)
        height = min(820, screen_h - 100)
        x = (screen_w - width) // 2
        y = (screen_h - height) // 2
        self.root.geometry(f"{width}x{height}+{x}+{y}")
        self.root.minsize(1080, 700)
        self.root.configure(bg=T.BG)

    # ------------------------------------------------ shell
    def _build_shell(self):
        self._build_sidebar()
        self._build_main_area()

    def _build_sidebar(self):
        sidebar = tk.Frame(self.root, bg=T.NAVY_900, width=232)
        sidebar.pack(side="left", fill="y")
        sidebar.pack_propagate(False)
        self.sidebar = sidebar

        # Brand
        brand = tk.Frame(sidebar, bg=T.NAVY_900)
        brand.pack(fill="x", padx=20, pady=(22, 16))

        mono = tk.Canvas(brand, width=42, height=42, bg=T.NAVY_900,
                         highlightthickness=0)
        W.rounded(mono, 1, 1, 41, 41, r=11, fill=T.NAVY_600, outline="")
        mono.create_text(21, 22, text="ETS", font=("Arial", 11, "bold"),
                         fill="#ffffff")
        mono.pack(side="left")

        titles = tk.Frame(brand, bg=T.NAVY_900)
        titles.pack(side="left", padx=(12, 0))
        tk.Label(titles, text="Event Ticketing", font=f("body_b"),
                 bg=T.NAVY_900, fg="#ffffff", anchor="w").pack(fill="x")
        tk.Label(titles, text="System", font=f("small"),
                 bg=T.NAVY_900, fg=T.ACCENT, anchor="w").pack(fill="x")

        self._rule(sidebar, T.NAVY_600)

        tk.Label(sidebar, text="MENU", font=f("tiny"), bg=T.NAVY_900,
                 fg=T.FAINT, anchor="w").pack(fill="x", padx=24, pady=(6, 4))

        self.nav_items = {}
        for key, label, icon, color in (
            ("dashboard", "Dashboard", "grid", T.ACCENT_SOFT),
            ("events", "Events", "calendar", "#86efac"),
            ("tickets", "Tickets", "ticket", "#c4b5fd"),
        ):
            self.nav_items[key] = NavItem(sidebar, self, key, label, icon, color)

        tk.Frame(sidebar, bg=T.NAVY_900).pack(fill="both", expand=True)

        self._rule(sidebar, T.NAVY_600)
        foot = tk.Frame(sidebar, bg=T.NAVY_900)
        foot.pack(fill="x", padx=24, pady=(12, 18))
        tk.Label(foot, text=f"© 2026 {APP_NAME}", font=f("tiny"),
                 bg=T.NAVY_900, fg=T.MUTED, anchor="w").pack(fill="x")
        tk.Label(foot, text=f"v{APP_VERSION} · Tkinter", font=f("tiny"),
                 bg=T.NAVY_900, fg=T.FAINT, anchor="w").pack(fill="x")

    def _rule(self, parent, color):
        tk.Frame(parent, bg=color, height=1).pack(fill="x", padx=18, pady=4)

    def _build_main_area(self):
        main = tk.Frame(self.root, bg=T.BG)
        main.pack(side="left", fill="both", expand=True)
        self.main = main

        # Header
        header = tk.Frame(main, bg=T.SURFACE, height=64,
                          highlightbackground=T.BORDER, highlightthickness=1)
        header.pack(fill="x")
        header.pack_propagate(False)

        head_left = tk.Frame(header, bg=T.SURFACE)
        head_left.pack(side="left", fill="y", padx=24, pady=10)

        self.page_title = tk.Label(head_left, text="Dashboard Overview",
                                   font=f("h1"), bg=T.SURFACE, fg=T.TEXT,
                                   anchor="w")
        self.page_title.pack(fill="x")
        self.page_subtitle = tk.Label(head_left, text="", font=f("small"),
                                      bg=T.SURFACE, fg=T.MUTED, anchor="w")
        self.page_subtitle.pack(fill="x")

        head_right = tk.Frame(header, bg=T.SURFACE)
        head_right.pack(side="right", padx=24)

        self.live_dot = icon_canvas(head_right, 10, T.SURFACE)
        self.live_dot.create_oval(2, 2, 8, 8, fill=T.GREEN, outline="")
        self.live_dot.pack(side="left", padx=(0, 6), pady=24)
        self.live_label = tk.Label(head_right, text="Live · 3s",
                                   font=f("small"), bg=T.SURFACE, fg=T.MUTED)
        self.live_label.pack(side="left")
        self.clock = tk.Label(head_right, text="", font=f("small_b"),
                              bg=T.SURFACE, fg=T.TEXT_2)
        self.clock.pack(side="left", padx=(16, 0))

        # Content container
        self.container = tk.Frame(main, bg=T.BG)
        self.container.pack(fill="both", expand=True)

        # Footer
        footer = tk.Frame(main, bg=T.SURFACE, height=38,
                          highlightbackground=T.BORDER, highlightthickness=1)
        footer.pack(fill="x", side="bottom")
        footer.pack_propagate(False)
        tk.Label(footer, text=f"© 2026 {APP_NAME} · All Rights Reserved",
                 font=f("tiny"), bg=T.SURFACE, fg=T.FAINT).pack(side="left",
                                                                padx=16)
        tk.Label(footer, text="Shortcuts:  Ctrl+N New   ·   F5 Refresh   ·   Delete Cancel",
                 font=f("tiny"), bg=T.SURFACE, fg=T.FAINT).pack(side="right",
                                                                padx=16)

    # ------------------------------------------------ clock
    def _tick_clock(self):
        import time
        self.clock.config(text=time.strftime("%H:%M:%S"))
        self._clock_job = self.root.after(1000, self._tick_clock)

    def set_live(self, on):
        state = (T.GREEN, "Live · 3s") if on else (T.BORDER, "—")
        self.live_dot.delete("all")
        self.live_dot.create_oval(2, 2, 8, 8, fill=state[0], outline="")
        self.live_label.config(text=state[1])

    # ------------------------------------------------ routing
    def navigate(self, page):
        if page == "tickets" and self.selected_event_id is None:
            messagebox.showwarning(
                "No Event Selected",
                "Please select an event on the Dashboard first.")
            page = "dashboard"

        self._stop_auto_refresh()
        self.page_actions = {"refresh": None, "new": None, "delete": None}

        for widget in self.container.winfo_children():
            widget.destroy()

        for key, item in self.nav_items.items():
            item.set_active(key == page)

        self.current_page = page

        if page == "dashboard":
            self.set_header("Dashboard Overview",
                            "Track sales and manage your events")
            self.set_live(True)
            self._build_dashboard_page()
        elif page == "events":
            self.set_header("Events Management",
                            "Create, edit and review your events")
            self.set_live(False)
            build_events_view(self.container, self)
        elif page == "tickets":
            self.set_header("Ticket Management", "")
            self.set_live(False)
            build_tickets_view(self.container, self)

    def set_header(self, title, subtitle):
        self.page_title.config(text=title)
        self.page_subtitle.config(text=subtitle)
        self.root.title(f"{APP_NAME} — {title}")

    def set_page_actions(self, refresh=None, new=None, delete=None):
        self.page_actions = {
            "refresh": refresh, "new": new, "delete": delete,
        }

    # ------------------------------------------------ shortcuts
    def _bind_shortcuts(self):
        self.root.bind("<Control-n>", lambda e: self._invoke("new"))
        self.root.bind("<Control-N>", lambda e: self._invoke("new"))
        self.root.bind("<F5>", lambda e: self._invoke("refresh"))
        self.root.bind("<Delete>", self._on_delete_key)

    def _invoke(self, which):
        action = self.page_actions.get(which)
        if action:
            action()

    def _on_delete_key(self, _event):
        focus = self.root.focus_get()
        if focus is not None and focus.winfo_class() in ("Entry", "Text",
                                                         "TCombobox"):
            return  # let the user edit text normally
        self._invoke("delete")

    # ------------------------------------------------ refresh
    def _stop_auto_refresh(self):
        if self.refresh_job is not None:
            self.root.after_cancel(self.refresh_job)
            self.refresh_job = None

    def _schedule_auto_refresh(self, ms=3000):
        self.refresh_job = self.root.after(ms, self._auto_refresh_tick)

    def _auto_refresh_tick(self):
        if self.current_page != "dashboard":
            return
        self.dashboard_refresh()
        self._schedule_auto_refresh()

    # =========================================================
    # Dashboard page
    # =========================================================
    def _build_dashboard_page(self):
        page = tk.Frame(self.container, bg=T.BG)
        page.pack(fill="both", expand=True)

        # ---- KPI row ------------------------------------------
        stats = tk.Frame(page, bg=T.BG)
        stats.pack(fill="x", padx=24, pady=(20, 8))
        for i in range(4):
            stats.columnconfigure(i, weight=1, uniform="kpi")

        self.kpi_sold = StatCard(stats, "Active Sold Tickets", T.BLUE,
                                 icon="ticket", sub="valid 0 · used 0")
        self.kpi_sold.grid(row=0, column=0, sticky="nsew", padx=(0, 8))

        self.kpi_revenue = StatCard(stats, "Total Revenue", T.GREEN,
                                    icon="dollar", sub="after discounts")
        self.kpi_revenue.grid(row=0, column=1, sticky="nsew", padx=8)

        self.kpi_used = StatCard(stats, "Checked-in Tickets", T.PURPLE,
                                 icon="check", sub="of active sold")
        self.kpi_used.grid(row=0, column=2, sticky="nsew", padx=8)

        self.kpi_left = StatCard(stats, "Remaining Tickets", T.ORANGE,
                                 icon="gauge", sub="of 0 capacity")
        self.kpi_left.grid(row=0, column=3, sticky="nsew", padx=(8, 0))

        # ---- Event info + quick actions ----------------------
        body = tk.Frame(page, bg=T.BG)
        body.pack(fill="both", expand=True, padx=24, pady=(8, 16))
        body.columnconfigure(0, weight=3)
        body.columnconfigure(1, weight=2)
        body.rowconfigure(0, weight=1)

        self._build_event_card(body)
        self._build_actions_card(body)

        self.load_event_options()
        self.dashboard_refresh()
        self._schedule_auto_refresh()

    def _build_event_card(self, parent):
        card = W.Card(parent, padding=18)
        card.grid(row=0, column=0, sticky="nsew", padx=(0, 10))

        tk.Label(card, text="Event Information", font=f("h2"),
                 bg=T.SURFACE, fg=T.TEXT, anchor="w").pack(fill="x")
        tk.Label(card, text="SELECT EVENT", font=f("tiny"), bg=T.SURFACE,
                 fg=T.MUTED, anchor="w").pack(fill="x", pady=(10, 4))

        self.event_var = tk.StringVar()
        self.event_combo = ttk.Combobox(card, textvariable=self.event_var,
                                        state="readonly", style="Modern.TCombobox")
        self.event_combo.pack(fill="x")
        self.event_combo.bind("<<ComboboxSelected>>", self._on_event_selected)

        tk.Frame(card, bg=T.BORDER, height=1).pack(fill="x", pady=(14, 10))

        meta = tk.Frame(card, bg=T.SURFACE)
        meta.pack(fill="x")
        for c in (0, 1):
            meta.columnconfigure(c, weight=1, uniform="meta")

        self.meta_labels = {}
        rows = (("venue", "Venue"), ("date", "Date"),
                ("general_price", "General Price"), ("vip_price", "VIP Price"))
        for index, (key, caption) in enumerate(rows):
            r, c = divmod(index, 2)
            cell = tk.Frame(meta, bg=T.SURFACE)
            cell.grid(row=r, column=c, sticky="ew", padx=(0, 12), pady=5)
            tk.Label(cell, text=caption.upper(), font=f("tiny"),
                     bg=T.SURFACE, fg=T.FAINT, anchor="w").pack(fill="x")
            value = tk.Label(cell, text="—", font=f("body_b"),
                             bg=T.SURFACE, fg=T.TEXT_2, anchor="w")
            value.pack(fill="x")
            self.meta_labels[key] = value

        tk.Frame(card, bg=T.BORDER, height=1).pack(fill="x", pady=(12, 10))

        self.bar_general = MiniBar(card, "GENERAL", T.BLUE)
        self.bar_general.pack(fill="x", pady=(0, 8))
        self.bar_vip = MiniBar(card, "VIP", T.PURPLE)
        self.bar_vip.pack(fill="x")

    def _build_actions_card(self, parent):
        card = W.Card(parent, padding=18)
        card.grid(row=0, column=1, sticky="nsew", padx=(10, 0))

        tk.Label(card, text="Quick Actions", font=f("h2"), bg=T.SURFACE,
                 fg=T.TEXT, anchor="w").pack(fill="x", pady=(0, 12))

        flat_button(card, "  Manage Events", lambda: self.navigate("events"),
                    bg=T.GREEN, hover=T.GREEN_D, font=f("body_b"),
                    pady=14).pack(fill="x", pady=(0, 10))
        flat_button(card, "  Manage Tickets", lambda: self.navigate("tickets"),
                    bg=T.PURPLE, hover=T.PURPLE_D, font=f("body_b"),
                    pady=14).pack(fill="x")

        tk.Frame(card, bg=T.BORDER, height=1).pack(fill="x", pady=(16, 12))
        tk.Label(card, text="TIPS", font=f("tiny"), bg=T.SURFACE,
                 fg=T.FAINT, anchor="w").pack(fill="x")
        tk.Label(card, text="Ctrl+N quick create\nF5 refresh view\nDelete cancels the selected ticket",
                 font=f("small"), bg=T.SURFACE, fg=T.MUTED, anchor="w",
                 justify="left").pack(fill="x", pady=(4, 0))

    # ------------------------------------------------ data
    def load_event_options(self):
        try:
            events = get_events()
            self.event_options = {
                f"{event['title']}  (ID: {event['event_id']})": event["event_id"]
                for event in events
            }
            self.event_combo["values"] = list(self.event_options.keys())

            if self.event_options:
                chosen = next((k for k, v in self.event_options.items()
                               if v == self.selected_event_id), None)
                chosen = chosen or list(self.event_options.keys())[0]
                self.event_var.set(chosen)
                self.selected_event_id = self.event_options[chosen]
            else:
                self.selected_event_id = None
                self.event_var.set("")
        except Exception as error:
            messagebox.showerror("Loading Error", str(error))

    def _on_event_selected(self, _event):
        self.selected_event_id = self.event_options.get(self.event_var.get())
        self.dashboard_refresh()

    def dashboard_refresh(self):
        """Refresh KPI values, meta rows and progress bars (3s auto)."""
        if not self.kpi_sold.winfo_exists():
            self._stop_auto_refresh()
            return

        if self.selected_event_id is None:
            self.kpi_sold.set(0, "no event selected")
            self.kpi_revenue.set(T.money(0), "—")
            self.kpi_used.set(0, "—")
            self.kpi_left.set(0, "—")
            for label in self.meta_labels.values():
                label.config(text="—")
            self.bar_general.set(0, 1, "0 / 0")
            self.bar_vip.set(0, 1, "0 / 0")
            self.page_subtitle.config(text="No events yet — create one from the Events page")
            return

        try:
            report = get_event_report(self.selected_event_id)
        except (ValueError, KeyError) as error:
            messagebox.showerror("Dashboard Error", str(error))
            return

        active_sold = report["valid_tickets"] + report["used_tickets"]
        self.kpi_sold.set(active_sold,
                          f"valid {report['valid_tickets']} · used {report['used_tickets']}")
        self.kpi_revenue.set(T.money(report["revenue_cents"]),
                             f"{report['cancelled_tickets']} cancelled")
        self.kpi_used.set(report["used_tickets"], "of active sold")
        self.kpi_left.set(report["remaining_tickets"],
                          f"of {report['capacity']} capacity")

        self.page_subtitle.config(
            text=f"{report['title']} · {report['venue']} · {report['start_at']}")

        self.meta_labels["venue"].config(text=report["venue"])
        self.meta_labels["date"].config(text=report["start_at"])
        self.meta_labels["general_price"].config(
            text=T.money(report["general_price_cents"]))
        self.meta_labels["vip_price"].config(
            text=T.money(report["vip_price_cents"]))

        general = report["ticket_types"].get("GENERAL", {"active_tickets": 0})
        vip = report["ticket_types"].get("VIP", {"active_tickets": 0})
        general_active = general["active_tickets"]
        vip_active = vip["active_tickets"]
        general_cap = max(report["capacity"] - report["vip_capacity"], 0)

        self.bar_general.set(general_active, general_cap,
                             f"{general_active} / {general_cap} sold")
        self.bar_vip.set(vip_active, report["vip_capacity"],
                         f"{vip_active} / {report['vip_capacity']} sold")

    def close(self):
        self._stop_auto_refresh()
        if self._clock_job:
            self.root.after_cancel(self._clock_job)
        self.root.destroy()


# ==============================================================
# Entry point
# ==============================================================

def make_dpi_aware():
    """Crisper text on Windows (ignored elsewhere)."""
    try:
        import ctypes
        ctypes.windll.shcore.SetProcessDpiAwareness(1)
    except Exception:
        pass


def main():
    make_dpi_aware()
    root = tk.Tk()
    app = TicketingApp(root)
    root.protocol("WM_DELETE_WINDOW", app.close)
    root.mainloop()


if __name__ == "__main__":
    main()
