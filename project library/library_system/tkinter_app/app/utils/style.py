"""
style.py - Centralised theming and widget-factory helpers.
All colour/font/padding constants live here so the rest of the
code never has raw literals scattered around (Clean Code rule).
"""

try:
    import tkinter as tk
    from tkinter import ttk
    _TKINTER_AVAILABLE = True
except ModuleNotFoundError:
    _TKINTER_AVAILABLE = False
    tk = None
    ttk = None

# ── Colour Palette ────────────────────────────────────────────
BG_DARK    = "#0f1117"
BG_CARD    = "#1a1d27"
BG_INPUT   = "#252836"
ACCENT     = "#6c63ff"
ACCENT_DARK= "#5a52e0"
SUCCESS    = "#2ecc71"
DANGER     = "#e74c3c"
WARNING    = "#f39c12"
TEXT_MAIN  = "#e8e8f0"
TEXT_DIM   = "#8888aa"
TEXT_WHITE = "#ffffff"
BORDER     = "#2e3148"

# ── Fonts ────────────────────────────────────────────────────
FONT_HEAD  = ("Segoe UI", 22, "bold")
FONT_TITLE = ("Segoe UI", 14, "bold")
FONT_LABEL = ("Segoe UI", 10)
FONT_ENTRY = ("Segoe UI", 10)
FONT_SMALL = ("Segoe UI", 9)
FONT_MONO  = ("Consolas", 10)

# ── Padding shortcuts ────────────────────────────────────────
PAD_S = 6
PAD_M = 12
PAD_L = 20


def apply_dark_theme(root):
    """Configure ttk styles for a consistent dark theme."""
    style = ttk.Style(root)
    style.theme_use("clam")

    style.configure(".",
        background=BG_DARK, foreground=TEXT_MAIN,
        fieldbackground=BG_INPUT, font=FONT_LABEL,
        bordercolor=BORDER, troughcolor=BG_CARD,
        selectbackground=ACCENT, selectforeground=TEXT_WHITE,
    )

    style.configure("TFrame", background=BG_DARK)
    style.configure("Card.TFrame", background=BG_CARD,
                    relief="flat", borderwidth=1)

    style.configure("TLabel", background=BG_DARK, foreground=TEXT_MAIN, font=FONT_LABEL)
    style.configure("Dim.TLabel", background=BG_DARK, foreground=TEXT_DIM, font=FONT_SMALL)
    style.configure("Title.TLabel", background=BG_DARK, foreground=TEXT_WHITE, font=FONT_TITLE)
    style.configure("Head.TLabel", background=BG_DARK, foreground=TEXT_WHITE, font=FONT_HEAD)
    style.configure("Card.TLabel", background=BG_CARD, foreground=TEXT_MAIN, font=FONT_LABEL)
    style.configure("Success.TLabel", background=BG_DARK, foreground=SUCCESS, font=FONT_LABEL)
    style.configure("Danger.TLabel", background=BG_DARK, foreground=DANGER, font=FONT_LABEL)

    style.configure("TEntry",
        fieldbackground=BG_INPUT, foreground=TEXT_MAIN,
        insertcolor=TEXT_MAIN, bordercolor=BORDER,
        lightcolor=BORDER, darkcolor=BORDER,
        font=FONT_ENTRY, padding=6,
    )
    style.map("TEntry",
        fieldbackground=[("focus", "#2d3050")],
        bordercolor=[("focus", ACCENT)],
    )

    style.configure("Accent.TButton",
        background=ACCENT, foreground=TEXT_WHITE,
        font=("Segoe UI", 10, "bold"), padding=(PAD_M, PAD_S),
        borderwidth=0, relief="flat",
    )
    style.map("Accent.TButton",
        background=[("active", ACCENT_DARK), ("pressed", ACCENT_DARK)],
        foreground=[("active", TEXT_WHITE)],
    )

    style.configure("Danger.TButton",
        background=DANGER, foreground=TEXT_WHITE,
        font=("Segoe UI", 10, "bold"), padding=(PAD_M, PAD_S),
        borderwidth=0, relief="flat",
    )
    style.map("Danger.TButton",
        background=[("active", "#c0392b")],
    )

    style.configure("Ghost.TButton",
        background=BG_CARD, foreground=TEXT_DIM,
        font=FONT_LABEL, padding=(PAD_M, PAD_S),
        borderwidth=1, relief="flat",
    )
    style.map("Ghost.TButton",
        background=[("active", BG_INPUT)],
        foreground=[("active", TEXT_MAIN)],
    )

    # Treeview
    style.configure("Treeview",
        background=BG_CARD, foreground=TEXT_MAIN,
        fieldbackground=BG_CARD, rowheight=28,
        bordercolor=BORDER, font=FONT_LABEL,
    )
    style.configure("Treeview.Heading",
        background=BG_INPUT, foreground=TEXT_WHITE,
        font=("Segoe UI", 10, "bold"), relief="flat",
        borderwidth=0,
    )
    style.map("Treeview",
        background=[("selected", ACCENT)],
        foreground=[("selected", TEXT_WHITE)],
    )

    style.configure("TNotebook", background=BG_DARK, borderwidth=0)
    style.configure("TNotebook.Tab",
        background=BG_CARD, foreground=TEXT_DIM,
        padding=(PAD_L, PAD_S), font=FONT_LABEL,
    )
    style.map("TNotebook.Tab",
        background=[("selected", ACCENT)],
        foreground=[("selected", TEXT_WHITE)],
    )

    style.configure("TCombobox",
        fieldbackground=BG_INPUT, foreground=TEXT_MAIN,
        background=BG_INPUT, font=FONT_ENTRY,
    )
    style.map("TCombobox", fieldbackground=[("readonly", BG_INPUT)])

    style.configure("TScrollbar",
        background=BG_CARD, troughcolor=BG_DARK,
        bordercolor=BG_DARK, arrowcolor=TEXT_DIM,
    )


def labelled_entry(parent, label: str, row: int,
                   show: str = "", width: int = 30):
    """
    Create a label + entry pair inside a grid parent.
    Returns the Entry widget.
    """
    ttk.Label(parent, text=label, style="Card.TLabel").grid(
        row=row, column=0, sticky="w", padx=PAD_M, pady=(PAD_S, 2)
    )
    entry = ttk.Entry(parent, show=show, width=width)
    entry.grid(row=row, column=1, sticky="ew", padx=PAD_M, pady=(PAD_S, 2))
    return entry


def scrolled_tree(parent, columns: tuple, headings: tuple,
                  col_widths: tuple = None):
    """
    Create a Treeview with a vertical scrollbar inside parent.
    Returns the Treeview widget.
    """
    frame = ttk.Frame(parent, style="Card.TFrame")
    frame.pack(fill="both", expand=True, padx=PAD_M, pady=PAD_S)

    vsb = ttk.Scrollbar(frame, orient="vertical")
    vsb.pack(side="right", fill="y")

    tree = ttk.Treeview(frame, columns=columns, show="headings",
                        yscrollcommand=vsb.set)
    tree.pack(fill="both", expand=True)
    vsb.config(command=tree.yview)

    for i, (col, heading) in enumerate(zip(columns, headings)):
        w = col_widths[i] if col_widths else 120
        tree.heading(col, text=heading)
        tree.column(col, width=w, anchor="w")

    # Alternate row colours
    tree.tag_configure("odd",  background=BG_CARD)
    tree.tag_configure("even", background=BG_INPUT)
    tree.tag_configure("overdue", background="#3a1a1a", foreground=DANGER)

    return tree


def populate_tree(tree, rows: list):
    """Clear and re-populate a Treeview with rows (list of tuples)."""
    tree.delete(*tree.get_children())
    for i, row in enumerate(rows):
        tag = "overdue" if (len(row) > 4 and str(row[-1]) == "Overdue") else (
              "even" if i % 2 == 0 else "odd")
        tree.insert("", "end", values=row, tags=(tag,))
