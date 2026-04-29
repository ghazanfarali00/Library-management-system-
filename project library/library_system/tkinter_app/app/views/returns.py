"""
returns.py - Book return tab.
Shows active lendings; allows librarian to process returns.
"""

import tkinter as tk
from tkinter import ttk, messagebox

from app.services.library import LibraryService
from app.models.lending import LendingModel
from app.utils.style import (
    BG_CARD, DANGER, SUCCESS, WARNING,
    PAD_L, PAD_M, PAD_S, FONT_LABEL,
    scrolled_tree, populate_tree,
)


class ReturnsTab:
    COLUMNS = ("id", "book", "member", "lent", "due", "fine", "status")
    HEADINGS = ("ID", "Book", "Member", "Lent On", "Due Date", "Fine (PKR)", "Status")
    WIDTHS   = (40, 220, 160, 100, 100, 90, 80)

    def __init__(self, notebook: ttk.Notebook):
        self.frame = ttk.Frame(notebook)
        notebook.add(self.frame, text="  📥 Returns  ")
        self._selected_id = None
        self._build_ui()
        self._refresh()

    def _build_ui(self) -> None:
        # Action panel at top
        top = ttk.Frame(self.frame, style="Card.TFrame")
        top.pack(fill="x", padx=PAD_M, pady=PAD_M, ipady=PAD_S)

        ttk.Label(top, text="Book Returns", style="Title.TLabel",
                  background=BG_CARD).pack(side="left", padx=PAD_M)

        self._lbl_msg = ttk.Label(top, text="", background=BG_CARD, font=FONT_LABEL)
        self._lbl_msg.pack(side="left", padx=PAD_L)

        ttk.Button(top, text="⟳ Refresh",
                   style="Ghost.TButton",
                   command=self._refresh).pack(side="right", padx=PAD_M)
        ttk.Button(top, text="Process Return",
                   style="Accent.TButton",
                   command=self._process_return).pack(side="right", padx=(0, PAD_S))

        # Fine detail panel
        detail = ttk.Frame(self.frame, style="Card.TFrame")
        detail.pack(fill="x", padx=PAD_M, pady=(0, PAD_M), ipady=PAD_S)

        self._lbl_detail = ttk.Label(detail,
            text="Select a row and click 'Process Return' to return a book.",
            background=BG_CARD, font=FONT_LABEL, foreground="#8888aa")
        self._lbl_detail.pack(padx=PAD_M, pady=PAD_S)

        # Tree
        self._tree = scrolled_tree(self.frame, self.COLUMNS, self.HEADINGS, self.WIDTHS)
        self._tree.bind("<<TreeviewSelect>>", self._on_select)

    def _set_message(self, text, ok=True):
        self._lbl_msg.config(text=text, foreground=SUCCESS if ok else DANGER)

    def _refresh(self) -> None:
        lendings = LibraryService.get_active_lendings()
        rows = []
        for l in lendings:
            fine = LendingModel.calculate_fine(l.id)
            from datetime import date
            status = "Overdue" if l.due_date < date.today().isoformat() else "On Time"
            rows.append((l.id, l.book_title, l.member_name,
                         l.lent_at, l.due_date,
                         f"{fine:.2f}", status))
        populate_tree(self._tree, rows)

    def _on_select(self, _event) -> None:
        sel = self._tree.selection()
        if not sel:
            return
        vals = self._tree.item(sel[0])["values"]
        self._selected_id = int(vals[0])
        fine = float(vals[5])
        status = vals[6]
        if status == "Overdue":
            self._lbl_detail.config(
                text=f"⚠  Book is OVERDUE. Fine if returned today: PKR {fine:.2f}",
                foreground=DANGER
            )
        else:
            self._lbl_detail.config(
                text=f"Book is on time. No fine.",
                foreground=SUCCESS
            )

    def _process_return(self) -> None:
        if not self._selected_id:
            self._set_message("Select a lending record first.", False)
            return

        ok, msg, fine = LibraryService.return_book(self._selected_id)
        self._set_message(msg, ok)
        if ok:
            if fine > 0:
                messagebox.showinfo(
                    "Fine Owed",
                    f"Book returned successfully.\n\nFine owed: PKR {fine:.2f}\n"
                    "Please collect fine payment. You can mark it paid in the Fines tab."
                )
            self._selected_id = None
            self._lbl_detail.config(
                text="Select a row and click 'Process Return' to return a book.",
                foreground="#8888aa"
            )
            self._refresh()
