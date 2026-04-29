"""
inventory.py - Inventory & Reports tab.
Shows summary statistics and full lending history.
"""

import tkinter as tk
from tkinter import ttk

from app.services.library import LibraryService
from app.utils.style import (
    BG_DARK, BG_CARD, BG_INPUT, ACCENT, SUCCESS, DANGER, WARNING,
    TEXT_WHITE, TEXT_DIM,
    PAD_L, PAD_M, PAD_S, FONT_TITLE, FONT_LABEL, FONT_SMALL,
    scrolled_tree, populate_tree,
)


class InventoryTab:
    def __init__(self, notebook: ttk.Notebook):
        self.frame = ttk.Frame(notebook)
        notebook.add(self.frame, text="  📊 Inventory  ")
        self._build_ui()
        self._refresh()

    def _build_ui(self) -> None:
        # Summary cards row
        self._stats_frame = ttk.Frame(self.frame)
        self._stats_frame.pack(fill="x", padx=PAD_M, pady=PAD_M)

        ctrl = ttk.Frame(self.frame)
        ctrl.pack(fill="x", padx=PAD_M, pady=(0, PAD_S))
        ttk.Label(ctrl, text="Full Lending History", style="Title.TLabel").pack(side="left")
        ttk.Button(ctrl, text="⟳ Refresh",
                   style="Ghost.TButton",
                   command=self._refresh).pack(side="right")

        columns = ("id", "book", "member", "lent", "due", "returned", "fine", "paid")
        headings = ("ID", "Book", "Member", "Lent On", "Due", "Returned", "Fine", "Paid")
        widths   = (40, 200, 150, 95, 95, 95, 80, 50)
        self._tree = scrolled_tree(self.frame, columns, headings, widths)

    def _make_stat_card(self, parent, label: str, value: str, color: str) -> None:
        card = tk.Frame(parent, bg=BG_CARD, pady=PAD_M, padx=PAD_L)
        card.pack(side="left", padx=(0, PAD_M), fill="y")
        tk.Label(card, text=value, bg=BG_CARD, fg=color,
                 font=("Segoe UI", 22, "bold")).pack()
        tk.Label(card, text=label, bg=BG_CARD, fg=TEXT_DIM,
                 font=FONT_SMALL).pack()

    def _refresh(self) -> None:
        # Clear stat cards
        for w in self._stats_frame.winfo_children():
            w.destroy()

        summary = LibraryService.inventory_summary()

        stats = [
            ("Total Books",    str(summary["total_books"]),    ACCENT),
            ("Total Copies",   str(summary["total_copies"]),   TEXT_WHITE),
            ("Available",      str(summary["available_copies"]), SUCCESS),
            ("Lent Out",       str(summary["lent_out"]),         WARNING),
            ("Members",        str(summary["total_members"]),    ACCENT),
            ("Active Loans",   str(summary["active_lendings"]),  TEXT_WHITE),
            ("Overdue",        str(summary["overdue_lendings"]),  DANGER),
            ("Fines Owed",     f'PKR {summary["total_fine_owed"]:.0f}', DANGER),
        ]
        for label, value, color in stats:
            self._make_stat_card(self._stats_frame, label, value, color)

        # Full history table
        lendings = LibraryService.get_all_lendings()
        rows = []
        for l in lendings:
            rows.append((
                l.id, l.book_title, l.member_name,
                l.lent_at, l.due_date,
                l.returned_at or "—",
                f"PKR {l.fine_amount:.2f}" if l.fine_amount else "—",
                "✓" if l.fine_paid else ("N/A" if not l.fine_amount else "✗"),
            ))
        populate_tree(self._tree, rows)
