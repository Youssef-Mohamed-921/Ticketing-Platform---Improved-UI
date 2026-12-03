"""
widgets.py — Reusable UI components built on pure tkinter.

Every visual piece used by the windows lives here so the design stays
consistent: cards, stat cards, form fields, tables with zebra rows,
progress bars, status badges and tiny canvas icons.
"""

import tkinter as tk
from tkinter import ttk

import theme as T
from theme import f, bind_hover


# ==============================================================
# Cards
# ==============================================================

class Card(tk.Frame):
    """White surface with a hairline border and optional hover tint."""

    def __init__(self, parent, padding=16, hover=False, bg=T.SURFACE, **kw):
        super().__init__(parent, bg=bg, padx=padding, pady=padding,
                         highlightbackground=T.BORDER,
                         highlightthickness=1, **kw)
        self._base_bg = bg
        if hover:
            self.bind("<Enter>", lambda e: self.config(
                highlightbackground=T.ACCENT, bg=T.BG))
            self.bind("<Leave>", lambda e: self.config(
                highlightbackground=T.BORDER, bg=self._base_bg))


def section_title(parent, text, sub=None):
    """Small heading + optional muted subtitle above a block."""
    box = tk.Frame(parent, bg=parent["bg"])
    box.pack(fill="x")
    tk.Label(box, text=text, font=f("h2"), bg=parent["bg"],
             fg=T.TEXT, anchor="w").pack(fill="x")
    if sub:
        tk.Label(box, text=sub, font=f("small"), bg=parent["bg"],
                 fg=T.MUTED, anchor="w").pack(fill="x", pady=(2, 0))
    return box


# ==============================================================
# Canvas icons (pure shapes — render identically everywhere)
# ==============================================================

def rounded(canvas, x0, y0, x1, y1, r=6, fill="", outline="", width=1):
    """Draw a rounded rectangle using an oval + two rectangles."""
    canvas.create_oval(x0, y0, x0 + 2 * r, y1, fill=fill, outline=outline, width=width)
    canvas.create_oval(x1 - 2 * r, y0, x1, y1, fill=fill, outline=outline, width=width)
    canvas.create_rectangle(x0 + r, y0, x1 - r, y1, fill=fill, outline=outline, width=width)


def icon_canvas(parent, size=30, bg="#ffffff"):
    return tk.Canvas(parent, width=size, height=size, bg=bg,
                     highlightthickness=0, bd=0)


def draw_ticket(canvas, size, color, weight=2):
    """Ticket stub: rounded body, notches and a perforation line."""
    m = size * 0.18
    canvas.create_rectangle(m, size * 0.3, size - m, size * 0.75,
                            outline=color, width=weight)
    canvas.create_oval(m - size * 0.09, size * 0.42, m + size * 0.09, size * 0.62,
                       fill="", outline=color, width=weight)
    canvas.create_oval(size - m - size * 0.09, size * 0.42,
                       size - m + size * 0.09, size * 0.62,
                       fill="", outline=color, width=weight)
    canvas.create_line(size * 0.55, size * 0.36, size * 0.55, size * 0.69,
                       fill=color, width=weight, dash=(2, 2))


def draw_dollar(canvas, size, color, weight=2):
    canvas.create_oval(size * 0.15, size * 0.15, size * 0.85, size * 0.85,
                       outline=color, width=weight)
    canvas.create_text(size * 0.5, size * 0.54, text="$",
                       font=("Arial", int(-size * 0.5), "bold"), fill=color)


def draw_check(canvas, size, color, weight=2):
    canvas.create_oval(size * 0.15, size * 0.15, size * 0.85, size * 0.85,
                       outline=color, width=weight)
    canvas.create_line(size * 0.32, size * 0.53, size * 0.45, size * 0.66,
                       fill=color, width=weight, capstyle="round")
    canvas.create_line(size * 0.45, size * 0.66, size * 0.68, size * 0.36,
                       fill=color, width=weight, capstyle="round")


def draw_gauge(canvas, size, color, weight=2):
    """Remaining seats: an outline circle with a filled inner dot."""
    canvas.create_oval(size * 0.18, size * 0.18, size * 0.82, size * 0.82,
                       outline=color, width=weight)
    canvas.create_oval(size * 0.38, size * 0.38, size * 0.62, size * 0.62,
                       fill=color, outline="")


def draw_grid(canvas, size, color, weight=2):
    """Dashboard icon: 2x2 mini grid."""
    gap = size * 0.08
    cell = (size - 2 * gap) / 2
    for row in (0, 1):
        for col in (0, 1):
            x0 = gap + col * (cell + gap)
            y0 = gap + row * (cell + gap)
            canvas.create_rectangle(x0, y0, x0 + cell, y0 + cell,
                                    fill=color, outline="")


def draw_calendar(canvas, size, color, weight=2):
    """Events icon: calendar with header line + pins."""
    m = size * 0.16
    canvas.create_rectangle(m, size * 0.28, size - m, size * 0.85,
                            outline=color, width=weight)
    canvas.create_line(m, size * 0.45, size - m, size * 0.45,
                       fill=color, width=weight)
    canvas.create_line(size * 0.36, size * 0.18, size * 0.36, size * 0.34,
                       fill=color, width=weight)
    canvas.create_line(size * 0.64, size * 0.18, size * 0.64, size * 0.34,
                       fill=color, width=weight)


ICON_DRAWERS = {
    "ticket": draw_ticket,
    "dollar": draw_dollar,
    "check": draw_check,
    "gauge": draw_gauge,
    "grid": draw_grid,
    "calendar": draw_calendar,
}


# ==============================================================
# Stat card
# ==============================================================

class StatCard(tk.Frame):
    """Dashboard KPI card: tinted icon, big number, caption, hover tint."""

    def __init__(self, parent, label, color, icon="ticket", sub=""):
        super().__init__(parent, bg=T.SURFACE, padx=16, pady=14,
                         highlightbackground=T.BORDER, highlightthickness=1)
        bind_hover(self, T.SURFACE, T.BG, field="bg")

        top = tk.Frame(self, bg=T.SURFACE)
        top.pack(fill="x")

        chip = icon_canvas(top, 34, bg=T.SURFACE)
        tint = T.lighten(color, 0.82)
        rounded(chip, 2, 2, 32, 32, r=8, fill=tint, outline="")
        ICON_DRAWERS[icon](chip, 34, color)
        chip.pack(side="left")

        self.value = tk.Label(top, text="0", font=f("stat"), bg=T.SURFACE,
                              fg=color, anchor="e")
        self.value.pack(side="right")

        tk.Label(self, text=label, font=f("small_b"), bg=T.SURFACE,
                 fg=T.MUTED, anchor="w").pack(fill="x", pady=(10, 0))
        self.sub_label = tk.Label(self, text=sub, font=f("tiny"), bg=T.SURFACE,
                                  fg=T.FAINT, anchor="w")
        self.sub_label.pack(fill="x")

    def set(self, value, sub=None):
        self.value.config(text=str(value))
        if sub is not None:
            self.sub_label.config(text=sub)


# ==============================================================
# Form field (label + entry with focus ring)
# ==============================================================

class Field(tk.Frame):
    """A labeled entry; its border turns blue when focused."""

    def __init__(self, parent, label, hint=None, width=30, show=None,
                 prefill="", mono=False, bg=T.SURFACE):
        super().__init__(parent, bg=bg)
        self.bg = bg

        tk.Label(self, text=label, font=f("small_b"), bg=bg,
                 fg=T.TEXT_2, anchor="w").pack(fill="x")

        wrap = tk.Frame(self, bg=T.BORDER_STRONG, padx=1, pady=1)
        wrap.pack(fill="x", pady=(4, 0))
        self.wrap = wrap

        self.entry = tk.Entry(
            wrap,
            width=width,
            font=f("mono") if mono else f("body"),
            bg="#ffffff",
            fg=T.TEXT,
            relief="flat",
            insertbackground=T.TEXT,
            show=show,
            disabledbackground="#f1f5f9",
            disabledforeground=T.MUTED,
        )
        self.entry.pack(fill="x", ipady=6)
        if prefill:
            self.entry.insert(0, str(prefill))

        self.entry.bind("<FocusIn>", lambda e: wrap.config(bg=T.BLUE))
        self.entry.bind("<FocusOut>", lambda e: wrap.config(bg=T.BORDER_STRONG))

        if hint:
            self.hint = tk.Label(self, text=hint, font=f("tiny"), bg=bg,
                                 fg=T.FAINT, anchor="w")
            self.hint.pack(fill="x", pady=(3, 0))
        else:
            self.hint = None

    def get(self):
        return self.entry.get().strip()

    def set_error(self, message=""):
        """Show / clear a red hint under the field."""
        if self.hint is None:
            self.hint = tk.Label(self, text="", font=f("tiny"), bg=self.bg,
                                 fg=T.RED, anchor="w")
            self.hint.pack(fill="x", pady=(3, 0))
        self.hint.config(text=message, fg=T.RED if message else T.FAINT)

    def focus(self):
        self.entry.focus_set()


# ==============================================================
# Search entry with placeholder
# ==============================================================

class SearchEntry(tk.Frame):
    """Entry with a magnifier glyph and a gray placeholder."""

    def __init__(self, parent, placeholder="Search...", width=24,
                 on_return=None, bg="#ffffff"):
        super().__init__(parent, bg=T.BORDER_STRONG, padx=1, pady=1)
        self.placeholder = placeholder
        self._bg = bg

        inner = tk.Frame(self, bg=bg)
        inner.pack(fill="both", expand=True)

        canvas = icon_canvas(inner, 16, bg=bg)
        canvas.create_oval(3, 3, 10, 10, outline=T.MUTED, width=1)
        canvas.create_line(9, 9, 13, 13, fill=T.MUTED, width=1)
        canvas.pack(side="left", padx=(8, 0), pady=7)

        self.entry = tk.Entry(inner, width=width, font=f("body"), bg=bg,
                              fg=T.TEXT, relief="flat", insertbackground=T.TEXT)
        self.entry.pack(side="left", fill="x", expand=True, padx=(6, 8), ipady=6)

        self._show_placeholder()
        self.entry.bind("<FocusIn>", self._on_focus_in)
        self.entry.bind("<FocusOut>", self._on_focus_out)
        if on_return:
            self.entry.bind("<Return>", lambda e: on_return())

        bind_hover(self, T.BORDER_STRONG, T.ACCENT)

    def _show_placeholder(self):
        self.entry.delete(0, "end")
        self.entry.insert(0, self.placeholder)
        self.entry.config(fg=T.FAINT)

    def _on_focus_in(self, _event):
        if self.entry.get() == self.placeholder and \
                self.entry.cget("fg") == T.FAINT:
            self.entry.delete(0, "end")
            self.entry.config(fg=T.TEXT)

    def _on_focus_out(self, _event):
        if not self.entry.get().strip():
            self._show_placeholder()

    def text(self):
        value = self.entry.get().strip()
        return "" if value == self.placeholder else value

    def clear(self):
        self._show_placeholder()


# ==============================================================
# Tables with zebra rows
# ==============================================================

class DataTable(ttk.Treeview):
    """Treeview styled by theme.py + helpers for zebra / status rows."""

    def __init__(self, parent, columns, headings, widths=None,
                 anchors=None, height=10, on_double=None):
        scrollbar = ttk.Scrollbar(parent, orient="vertical",
                                  style="Modern.Vertical.TScrollbar")
        super().__init__(parent, columns=list(columns), show="headings",
                         height=height, style="Modern.Treeview",
                         yscrollcommand=scrollbar.set, selectmode="browse")
        scrollbar.config(command=self.yview)

        for index, column in enumerate(columns):
            anchor = (anchors or {}).get(column, "w")
            self.heading(column, text=headings[index], anchor=anchor)
            self.column(
                column,
                width=(widths or {}).get(column, 110),
                anchor=anchor,
                stretch=True,
            )

        # Zebra + status tags
        self.tag_configure("odd", background="#f8fafc")
        for status, colors in T.STATUS.items():
            self.tag_configure(status, background=colors["soft"],
                               foreground=colors["fg"])
            self.tag_configure(f"{status}.odd", background=colors["zebra"],
                               foreground=colors["fg"])

        if on_double:
            self.bind("<Double-1>", lambda e: on_double())

        self._row_index = 0
        self.scrollbar = scrollbar

    def pack_table(self, **kw):
        self.scrollbar.pack(side="right", fill="y")
        kw.setdefault("side", "left")
        kw.setdefault("fill", "both")
        kw.setdefault("expand", True)
        self.pack(**kw)

    def clear(self):
        for item in self.get_children():
            self.delete(item)
        self._row_index = 0

    def add_zebra(self, values, status=None):
        """Insert a row; alternating tints, optionally by ticket status."""
        if status:
            tag = status if self._row_index % 2 == 0 else f"{status}.odd"
            tags = (tag,)
        else:
            tags = ("odd",) if self._row_index % 2 == 1 else ()
        self.insert("", "end", values=values, tags=tags)
        self._row_index += 1

    def selected_values(self):
        selection = self.selection()
        if not selection:
            return None
        return self.item(selection[0])["values"]


# ==============================================================
# Mini progress bar (canvas)
# ==============================================================

class MiniBar(tk.Frame):
    """Slim rounded progress bar with a caption label on the left."""

    def __setitem__(self, key, value):
        if key == "bg":
            self._bg = value
        super().__setitem__(key, value)

    def __init__(self, parent, label, color, caption="", bg=T.SURFACE):
        self._bg = bg
        super().__init__(parent, bg=bg)

        head = tk.Frame(self, bg=bg)
        head.pack(fill="x")
        tk.Label(head, text=label, font=f("small_b"), bg=bg,
                 fg=T.TEXT_2, anchor="w").pack(side="left")
        self.caption = tk.Label(head, text=caption, font=f("small"),
                                bg=bg, fg=T.MUTED, anchor="e")
        self.caption.pack(side="right")

        self.canvas = tk.Canvas(self, height=8, bg=bg, highlightthickness=0)
        self.canvas.pack(fill="x", pady=(5, 2))
        self.color = color

    def set(self, value, maximum, caption=None):
        self.canvas.delete("all")
        if caption is not None:
            self.caption.config(text=caption)

        self.canvas.update_idletasks()
        width = max(self.canvas.winfo_width(), 120)
        radius = 4
        # track
        self.canvas.create_rectangle(0, 0, width, 8, fill=T.BORDER, outline="")
        # fill
        if maximum > 0:
            fill_width = int(width * min(value / maximum, 1.0))
            if fill_width >= 2:
                self.canvas.create_rectangle(
                    0, 0, fill_width, 8, fill=self.color, outline="")
        # round the ends a little
        self.canvas.create_oval(0, 0, 2 * radius, 8, fill=T.BORDER, outline="")
        if maximum > 0 and value > 0:
            fill_width = int(width * min(value / maximum, 1.0))
            self.canvas.create_oval(0, 0, radius, 8, fill=self.color, outline="")


# ==============================================================
# Status badge / chip
# ==============================================================

class Badge(tk.Label):
    """Pill-like label for ticket statuses and small counters."""

    def __init__(self, parent, text, fg, bg, size="small"):
        super().__init__(parent, text=text, font=f(f"{size}_b"), fg=fg,
                         bg=bg, padx=10, pady=3)


def status_badge(parent, status):
    colors = T.STATUS.get(status, {"fg": T.MUTED, "chip": T.BORDER})
    return Badge(parent, status, colors["fg"], colors["chip"])


# ==============================================================
# Empty / hint row for tables
# ==============================================================

def hint_row(parent, text):
    """Muted hint line (e.g. 'Double-click a row to edit')."""
    return tk.Label(parent, text=text, font=f("tiny"), bg=parent["bg"],
                    fg=T.FAINT, anchor="w")


def center_over(win, host, y_ratio=0.3):
    """Center a Toplevel dialog over its host window."""
    win.update_idletasks()
    w = win.winfo_reqwidth()
    h = win.winfo_reqheight()
    x = host.winfo_rootx() + (host.winfo_width() - w) // 2
    y = host.winfo_rooty() + int((host.winfo_height() - h) * y_ratio)
    win.geometry(f"+{max(x, 40)}+{max(y, 30)}")
