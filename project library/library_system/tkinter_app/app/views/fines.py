"""
fines.py - Fine calculation and payment management tab.
"""

import tkinter as tk
from tkinter import ttk, messagebox

from app.services.library import LibraryService
from app.models.lending import LendingModel
from app.utils.style import (
    BG_CARD, DANGER, SUCCESS, WARNING, TEXT_DIM,
    PAD_L, PAD_M, PAD_S, FONT_LABEL, FONT_SMALL,
    scrolled_tree, populate_tree,
)


class FinesTab:
    COLUMNS = ("id", "book", "member", "due", "returned", "fine", "paid")
    HEADINGS = ("ID", "Book", "Member", "Due Date", "Returned", "Fine (PKR)", "Paid")
    WIDTHS   = (40, 220, 160, 100, 100, 90, 50)

    def __init__(self, notebook: ttk.Notebook):
        self.frame = ttk.Frame(notebook)
        notebook.add(self.frame, text="  💰 Fines  ")
        self._selected_id = None
        self._build_ui()
        self._refresh()

    def _build_ui(self) -> None:
        top = ttk.Frame(self.frame, style="Card.TFrame")
        top.pack(fill="x", padx=PAD_M, pady=PAD_M, ipady=PAD_S)

        ttk.Label(top, text="Fine Management", style="Title.TLabel",
                  background=BG_CARD).pack(side="left", padx=PAD_M)

        self._lbl_msg = ttk.Label(top, text="", background=BG_CARD, font=FONT_LABEL)
        self._lbl_msg.pack(side="left", padx=PAD_L)

        ttk.Button(top, text="⟳ Refresh",
                   style="Ghost.TButton",
                   command=self._refresh).pack(side="right", padx=PAD_M)
        ttk.Button(top, text="Mark Fine Paid",
                   style="Accent.TButton",
                   command=self._mark_paid).pack(side="right", padx=(0, PAD_S))

        # Rate info
        info = ttk.Frame(self.frame, style="Card.TFrame")
        info.pack(fill="x", padx=PAD_M, pady=(0, PAD_M), ipady=4)
        ttk.Label(info,
                  text="Fine rate: PKR 5.00 per day overdue  |  Select a row and click 'Mark Fine Paid' to record payment.",
                  background=BG_CARD, font=FONT_SMALL, foreground=TEXT_DIM).pack(
            padx=PAD_M, pady=2
        )

        self._tree = scrolled_tree(self.frame, self.COLUMNS, self.HEADINGS, self.WIDTHS)
        self._tree.bind("<<TreeviewSelect>>", self._on_select)

    def _set_message(self, text, ok=True):
        self._lbl_msg.config(text=text, foreground=SUCCESS if ok else DANGER)

    def _refresh(self) -> None:
        # Show returned lendings with a fine
        lendings = LibraryService.get_all_lendings()
        rows = []
        for l in lendings:
            if l.returned_at and l.fine_amount and l.fine_amount > 0:
                rows.append((
                    l.id, l.book_title, l.member_name,
                    l.due_date, l.returned_at,
                    f"{l.fine_amount:.2f}",
                    "✓ Paid" if l.fine_paid else "✗ Unpaid"
                ))
        populate_tree(self._tree, rows)

    def _on_select(self, _event) -> None:
        sel = self._tree.selection()
        if sel:
            self._selected_id = int(self._tree.item(sel[0])["values"][0])

    def _mark_paid(self) -> None:
        if not self._selected_id:
            self._set_message("Select a fine record first.", False)
            return
        ok, msg = LibraryService.mark_fine_paid(self._selected_id)
        self._set_message(msg, ok)
        if ok:
            self._refresh()
