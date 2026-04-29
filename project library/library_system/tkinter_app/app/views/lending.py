"""
lending.py - Book lending (issuing) tab.
"""

import tkinter as tk
from tkinter import ttk, messagebox

from app.services.library import LibraryService
from app.utils.style import (
    BG_CARD, DANGER, SUCCESS, WARNING,
    PAD_L, PAD_M, PAD_S, FONT_LABEL,
    scrolled_tree, populate_tree,
)


class LendingTab:
    COLUMNS = ("id", "book_id", "member_id", "book", "member", "lent", "due")
    HEADINGS = ("ID", "Book ID", "Mem ID", "Book Title", "Member", "Lent Date", "Due Date")
    WIDTHS   = (40, 60, 55, 220, 160, 100, 100)

    def __init__(self, notebook: ttk.Notebook):
        self.frame = ttk.Frame(notebook)
        notebook.add(self.frame, text="  📤 Lend Book  ")
        self._build_ui()
        self._refresh()

    def _build_ui(self) -> None:
        left = ttk.Frame(self.frame, style="Card.TFrame", width=340)
        left.pack(side="left", fill="y", padx=(PAD_M, 0), pady=PAD_M)
        left.pack_propagate(False)
        left.columnconfigure(1, weight=1)

        ttk.Label(left, text="Lend a Book", style="Title.TLabel",
                  background=BG_CARD).grid(
            row=0, column=0, columnspan=2, padx=PAD_M, pady=(PAD_L, PAD_M), sticky="w"
        )

        # Book selector
        ttk.Label(left, text="Select Book", style="Card.TLabel").grid(
            row=1, column=0, columnspan=2, sticky="w", padx=PAD_M, pady=(PAD_S, 1)
        )
        self._book_var = tk.StringVar()
        self._book_combo = ttk.Combobox(left, textvariable=self._book_var,
                                        state="readonly", width=34)
        self._book_combo.grid(row=2, column=0, columnspan=2,
                              sticky="ew", padx=PAD_M, pady=(0, PAD_S))

        # Member selector
        ttk.Label(left, text="Select Member", style="Card.TLabel").grid(
            row=3, column=0, columnspan=2, sticky="w", padx=PAD_M, pady=(PAD_S, 1)
        )
        self._member_var = tk.StringVar()
        self._member_combo = ttk.Combobox(left, textvariable=self._member_var,
                                          state="readonly", width=34)
        self._member_combo.grid(row=4, column=0, columnspan=2,
                                sticky="ew", padx=PAD_M, pady=(0, PAD_S))

        # Due days
        ttk.Label(left, text="Loan Period (days)", style="Card.TLabel").grid(
            row=5, column=0, columnspan=2, sticky="w", padx=PAD_M, pady=(PAD_S, 1)
        )
        self._days_var = tk.StringVar(value="14")
        ttk.Entry(left, textvariable=self._days_var, width=10).grid(
            row=6, column=0, columnspan=2, sticky="w", padx=PAD_M, pady=(0, PAD_M)
        )

        self._lbl_msg = ttk.Label(left, text="", wraplength=300,
                                  background=BG_CARD, font=FONT_LABEL)
        self._lbl_msg.grid(row=7, column=0, columnspan=2, padx=PAD_M)

        ttk.Button(left, text="Issue Book",
                   style="Accent.TButton",
                   command=self._lend).grid(
            row=8, column=0, columnspan=2, sticky="ew", padx=PAD_M, pady=PAD_M
        )
        ttk.Button(left, text="⟳ Reload Lists",
                   style="Ghost.TButton",
                   command=self._load_combos).grid(
            row=9, column=0, columnspan=2, sticky="ew", padx=PAD_M
        )

        right = ttk.Frame(self.frame)
        right.pack(side="right", fill="both", expand=True, padx=PAD_M, pady=PAD_M)

        ttk.Label(right, text="Active Lendings", style="Title.TLabel").pack(anchor="w")
        ttk.Button(right, text="⟳ Refresh",
                   style="Ghost.TButton",
                   command=self._refresh).pack(anchor="e")

        self._tree = scrolled_tree(right, self.COLUMNS, self.HEADINGS, self.WIDTHS)

        self._load_combos()

    def _load_combos(self) -> None:
        books = LibraryService.get_all_books()
        self._books_map = {f"[{b.id}] {b.title} ({b.available_copies} avail)": b.id
                          for b in books if b.available_copies > 0}
        self._book_combo["values"] = list(self._books_map.keys())

        members = LibraryService.get_all_members()
        self._members_map = {f"[{m.id}] {m.name}": m.id for m in members}
        self._member_combo["values"] = list(self._members_map.keys())

    def _refresh(self) -> None:
        lendings = LibraryService.get_active_lendings()
        rows = [(l.id, l.book_id, l.member_id,
                 l.book_title, l.member_name,
                 l.lent_at, l.due_date) for l in lendings]
        populate_tree(self._tree, rows)

    def _set_message(self, text, ok=True):
        self._lbl_msg.config(text=text, foreground=SUCCESS if ok else DANGER)

    def _lend(self) -> None:
        book_key   = self._book_var.get()
        member_key = self._member_var.get()
        days_str   = self._days_var.get().strip()

        if not book_key:
            self._set_message("Please select a book.", False); return
        if not member_key:
            self._set_message("Please select a member.", False); return

        try:
            days = int(days_str)
            if days < 1:
                raise ValueError
        except ValueError:
            self._set_message("Loan period must be a positive number.", False)
            return

        book_id   = self._books_map[book_key]
        member_id = self._members_map[member_key]

        ok, msg = LibraryService.lend_book(book_id, member_id, days)
        self._set_message(msg, ok)
        if ok:
            self._book_var.set("")
            self._member_var.set("")
            self._load_combos()
            self._refresh()
