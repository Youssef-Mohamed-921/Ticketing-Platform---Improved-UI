"""
theme.py — Central design system for the Event Ticketing System UI.

Holds the color palette, typography and a few small helpers so every
window shares exactly the same look and feel.
"""

import tkinter as tk
import tkinter.font as tkfont

# ==============================================================
# Palette  (navy identity, Tailwind-based)
# ==============================================================

NAVY_900 = "#172554"   # sidebar / main brand
NAVY_800 = "#1e2f63"   # sidebar hover
NAVY_700 = "#25417f"   # sidebar active item
NAVY_600 = "#2d4ea3"   # deeper accents on navy
ACCENT = "#60a5fa"     # light blue accent used on navy
ACCENT_SOFT = "#93c5fd"

BG = "#f1f5f9"         # app background
SURFACE = "#ffffff"    # cards
BORDER = "#e2e8f0"     # card borders
BORDER_STRONG = "#cbd5e1"

TEXT = "#0f172a"
TEXT_2 = "#334155"
MUTED = "#64748b"
FAINT = "#94a3b8"

BLUE = "#2563eb"; BLUE_D = "#1d4ed8"; BLUE_T = "#dbeafe"; BLUE_SOFT = "#eff6ff"
GREEN = "#16a34a"; GREEN_D = "#15803d"; GREEN_T = "#dcfce7"; GREEN_SOFT = "#f0fdf4"
PURPLE = "#7c3aed"; PURPLE_D = "#6d28d9"; PURPLE_T = "#ede9fe"; PURPLE_SOFT = "#f5f3ff"
ORANGE = "#ea580c"; ORANGE_D = "#c2410c"; ORANGE_T = "#ffedd5"
RED = "#dc2626"; RED_D = "#b91c1c"; RED_T = "#fee2e2"; RED_SOFT = "#fef2f2"
AMBER = "#f59e0b"; AMBER_D = "#d97706"; AMBER_T = "#fef3c7"

# Ticket status colors (even = normal tint, zebra = one step deeper)
STATUS = {
    "VALID": {
        "fg": GREEN_D, "chip": GREEN_T, "soft": GREEN_SOFT, "zebra": "#e6f7ee",
    },
    "USED": {
        "fg": BLUE_D, "chip": BLUE_T, "soft": BLUE_SOFT, "zebra": "#e3eefd",
    },
    "CANCELLED": {
        "fg": RED_D, "chip": RED_T, "soft": RED_SOFT, "zebra": "#fde9e9",
    },
}

# ==============================================================
# Typography
# ==============================================================

FONT_FAMILY = "Arial"          # resolved at runtime by resolve_fonts()
MONO_FAMILY = "Courier New"

FONT = None  # dict of named fonts, filled by resolve_fonts()


def resolve_fonts(root):
    """Pick the best-looking font family available on this machine."""
    global FONT_FAMILY, MONO_FAMILY, FONT

    available = set(tkfont.families(root))
    for candidate in ("Segoe UI", "Arial", "Helvetica", "DejaVu Sans"):
        if candidate in available:
            FONT_FAMILY = candidate
            break
    for candidate in ("Consolas", "Courier New", "DejaVu Sans Mono"):
        if candidate in available:
            MONO_FAMILY = candidate
            break

    FONT = {
        "hero": (FONT_FAMILY, 24, "bold"),
        "h1": (FONT_FAMILY, 17, "bold"),
        "h2": (FONT_FAMILY, 13, "bold"),
        "h3": (FONT_FAMILY, 11, "bold"),
        "body": (FONT_FAMILY, 10),
        "body_b": (FONT_FAMILY, 10, "bold"),
        "small": (FONT_FAMILY, 9),
        "small_b": (FONT_FAMILY, 9, "bold"),
        "tiny": (FONT_FAMILY, 8, "bold"),
        "stat": (FONT_FAMILY, 21, "bold"),
        "mono": (MONO_FAMILY, 10, "bold"),
    }
    return FONT


def f(name):
    """Shortcut: f("h1") -> ("Segoe UI", 17, "bold")."""
    return FONT[name] if FONT else ("Arial", 10)


# ==============================================================
# ttk global styles
# ==============================================================

def apply_ttk_styles(root):
    """Configure ttk widgets (Treeview, Combobox, Scrollbar) once for the app."""
    style = ttk_style(root)
    style.theme_use("clam")

    # ---- Combobox ---------------------------------------------
    style.configure(
        "Modern.TCombobox",
        padding=(12, 9),
        font=f("body_b"),
        fieldbackground="#ffffff",
        background="#e2e8f0",
        foreground=TEXT,
        bordercolor=BORDER_STRONG,
        lightcolor="#ffffff",
        darkcolor=BORDER_STRONG,
        arrowcolor=NAVY_900,
        arrowsize=14,
    )
    style.map(
        "Modern.TCombobox",
        fieldbackground=[("readonly", "#ffffff"), ("focus", "#ffffff")],
        bordercolor=[("focus", BLUE), ("hover", ACCENT)],
        foreground=[("readonly", TEXT)],
    )

    root.option_add("*TCombobox*Listbox.font", f("body"))
    root.option_add("*TCombobox*Listbox.background", "#ffffff")
    root.option_add("*TCombobox*Listbox.foreground", TEXT_2)
    root.option_add("*TCombobox*Listbox.selectBackground", BLUE)
    root.option_add("*TCombobox*Listbox.selectForeground", "#ffffff")
    root.option_add("*TCombobox*Listbox.relief", "flat")

    # ---- Treeview ---------------------------------------------
    style.configure(
        "Modern.Treeview",
        background="#ffffff",
        foreground=TEXT_2,
        rowheight=34,
        fieldbackground="#ffffff",
        font=f("body"),
        borderwidth=0,
    )
    style.configure(
        "Modern.Treeview.Heading",
        background="#f1f5f9",
        foreground=MUTED,
        font=f("small_b"),
        padding=(10, 8),
        borderwidth=0,
    )
    style.map(
        "Modern.Treeview.Heading",
        background=[("active", "#e2e8f0")],
    )
    style.map(
        "Modern.Treeview",
        background=[("selected", BLUE_T)],
        foreground=[("selected", TEXT)],
    )

    # ---- Scrollbar --------------------------------------------
    style.configure(
        "Modern.Vertical.TScrollbar",
        troughcolor=BG,
        background=BORDER_STRONG,
        bordercolor=BG,
        lightcolor=BG,
        darkcolor=BG,
        arrowcolor=MUTED,
        relief="flat",
    )
    style.map(
        "Modern.Vertical.TScrollbar",
        background=[("active", MUTED), ("pressed", TEXT_2)],
    )

    return style


def ttk_style(root):
    from tkinter import ttk
    return ttk.Style(root)


# ==============================================================
# Small shared helpers
# ==============================================================

def bind_hover(widget, normal, hovered, field="bg"):
    """Classic hover color swap used by buttons and cards."""
    widget.bind("<Enter>", lambda e: widget.config(**{field: hovered}))
    widget.bind("<Leave>", lambda e: widget.config(**{field: normal}))


def flat_button(parent, text, command, bg=BLUE, fg="white", hover=None,
                font=None, padx=18, pady=9, cursor="hand2", **extra):
    """A tk.Button with a proper hover state (pure tkinter, no deps)."""
    hover = hover or darken(bg)
    button = tk.Button(
        parent,
        text=text,
        command=command,
        bg=bg,
        fg=fg,
        activebackground=hover,
        activeforeground=fg,
        disabledforeground="#c7d2fe",
        font=font or f("body_b"),
        relief="flat",
        bd=0,
        cursor=cursor,
        padx=padx,
        pady=pady,
        **extra,
    )
    bind_hover(button, bg, hover)
    return button


def ghost_button(parent, text, command, fg=TEXT_2, hover_bg="#e2e8f0",
                 font=None, padx=16, pady=9, **extra):
    """Subtle secondary button: white face, gray border, tint on hover."""
    button = tk.Button(
        parent,
        text=text,
        command=command,
        bg="#ffffff",
        fg=fg,
        activebackground=hover_bg,
        activeforeground=fg,
        font=font or f("body_b"),
        relief="solid",
        bd=1,
        cursor="hand2",
        padx=padx,
        pady=pady,
        **extra,
    )
    bind_hover(button, "#ffffff", "#f8fafc")
    return button


_DARKEN_CACHE = {}


def darken(hex_color, amount=0.14):
    """Return a slightly darker shade of a #rrggbb color (cached)."""
    if hex_color in _DARKEN_CACHE:
        return _DARKEN_CACHE[hex_color]

    value = hex_color.lstrip("#")
    r, g, b = (int(value[i:i + 2], 16) for i in (0, 2, 4))
    r, g, b = (max(0, int(c * (1 - amount))) for c in (r, g, b))
    result = f"#{r:02x}{g:02x}{b:02x}"
    _DARKEN_CACHE[hex_color] = result
    return result


def lighten(hex_color, amount=0.18):
    """Return a slightly lighter shade of a #rrggbb color."""
    value = hex_color.lstrip("#")
    r, g, b = (int(value[i:i + 2], 16) for i in (0, 2, 4))
    r, g, b = (int(c + (255 - c) * amount) for c in (r, g, b))
    return f"#{r:02x}{g:02x}{b:02x}"


def money(cents):
    """Format cents as a USD string."""
    return f"${cents / 100:,.2f}"
