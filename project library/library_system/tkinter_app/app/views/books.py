"""
books.py - Books management tab.
Provides Add / Edit / Remove operations with live search.
"""

import tkinter as tk
from tkinter import ttk, messagebox

from app.services.library import LibraryService
from app.utils.style import (
    BG_DARK, BG_CARD, BG_INPUT, ACCENT, DANGER, SUCCESS,
    TEXT_WHITE, TEXT_DIM, PAD_L, PAD_M, PAD_S,
    FONT_TITLE, FONT_LABEL,
    scrolled_tree, populate_tree,
)


class BooksTab:
    """Tab embedded in the main Notebook for book management."""

    COLUMNS = ("id", "title", "author", "isbn", "genre", "total", "available")
    HEADINGS = ("ID", "Title", "Author", "ISBN", "Genre", "Total", "Available")
    WIDTHS   = (40, 240, 180, 130, 100, 55, 70)

    def __init__(self, notebook: ttk.Notebook):
        self.frame = ttk.Frame(notebook)
        notebook.add(self.frame, text="  📖 Books  ")
        self._selected_id: int | None = None
        self._build_ui()
        self._refresh()

    def _build_ui(self) -> None:
        # ── Left panel: form ──────────────────────────────────
        left = ttk.Frame(self.frame, style="Card.TFrame", width=320)
        left.pack(side="left", fill="y", padx=(PAD_M, 0), pady=PAD_M)
        left.pack_propagate(False)
        left.columnconfigure(1, weight=1)

        ttk.Label(left, text="Book Details", style="Title.TLabel",
                  background=BG_CARD).grid(
            row=0, column=0, columnspan=2, padx=PAD_M, pady=(PAD_L, PAD_M), sticky="w"
        )

        fields = [
            ("Title *", "title"), ("Author *", "author"),
            ("ISBN *", "isbn"),   ("Genre",    "genre"),
            ("Copies *", "copies"),
        ]
        self._entries: dict[str, ttk.Entry] = {}
        for i, (label, key) in enumerate(fields, start=1):
            ttk.Label(left, text=label, style="Card.TLabel").grid(
                row=i * 2 - 1, column=0, columnspan=2,
                sticky="w", padx=PAD_M, pady=(PAD_S, 1)
            )
            entry = ttk.Entry(left, width=32)
            entry.grid(row=i * 2, column=0, columnspan=2,
                       sticky="ew", padx=PAD_M, pady=(0, 2))
            self._entries[key] = entry

        self._lbl_msg = ttk.Label(left, text="", wraplength=280,
                                  background=BG_CARD, font=FONT_LABEL)
        self._lbl_msg.grid(row=11, column=0, columnspan=2, padx=PAD_M, pady=PAD_S)

        btn_frame = ttk.Frame(left, style="Card.TFrame")
        btn_frame.grid(row=12, column=0, columnspan=2,
                       sticky="ew", padx=PAD_M, pady=PAD_M)
        btn_frame.columnconfigure((0, 1), weight=1)

        ttk.Button(btn_frame, text="Add Book",
                   style="Accent.TButton",
                   command=self._add).grid(row=0, column=0, sticky="ew", padx=(0, 4))
        ttk.Button(btn_frame, text="Update",
                   style="Ghost.TButton",
                   command=self._update).grid(row=0, column=1, sticky="ew")
        ttk.Button(btn_frame, text="Delete",
                   style="Danger.TButton",
                   command=self._delete).grid(row=1, column=0, columnspan=2,
                                              sticky="ew", pady=(PAD_S, 0))
        ttk.Button(btn_frame, text="Clear Form",
                   style="Ghost.TButton",
                   command=self._clear_form).grid(row=2, column=0, columnspan=2,
                                                  sticky="ew", pady=(PAD_S, 0))

        # ── Right panel: table ────────────────────────────────
        right = ttk.Frame(self.frame)
        right.pack(side="right", fill="both", expand=True, padx=PAD_M, pady=PAD_M)

        # Search bar
        search_row = ttk.Frame(right)
        search_row.pack(fill="x", pady=(0, PAD_S))
        ttk.Label(search_row, text="Search:").pack(side="left", padx=(0, PAD_S))
        self._search_var = tk.StringVar()
        self._search_var.trace_add("write", lambda *_: self._refresh())
        ttk.Entry(search_row, textvariable=self._search_var,
                  width=40).pack(side="left")
        ttk.Button(search_row, text="⟳ Refresh",
                   style="Ghost.TButton",
                   command=self._refresh).pack(side="right")

        self._tree = scrolled_tree(right, self.COLUMNS, self.HEADINGS, self.WIDTHS)
        self._tree.bind("<<TreeviewSelect>>", self._on_select)

    # ── Helpers ───────────────────────────────────────────────

    def _set_message(self, text: str, ok: bool = True) -> None:
        color = SUCCESS if ok else DANGER
        self._lbl_msg.config(text=text, foreground=color)

    def _clear_form(self) -> None:
        for entry in self._entries.values():
            entry.delete(0, "end")
        self._selected_id = None
        self._lbl_msg.config(text="")

    def _fill_form(self, book) -> None:
        self._clear_form()
        self._selected_id = book.id
        self._entries["title"].insert(0, book.title)
        self._entries["author"].insert(0, book.author)
        self._entries["isbn"].insert(0, book.isbn)
        self._entries["genre"].insert(0, book.genre)
        self._entries["copies"].insert(0, str(book.total_copies))

    def _refresh(self) -> None:
        query = self._search_var.get().strip()
        if query:
            books = LibraryService.search_books(query)
        else:
            books = LibraryService.get_all_books()
        rows = [(b.id, b.title, b.author, b.isbn,
                 b.genre, b.total_copies, b.available_copies) for b in books]
        populate_tree(self._tree, rows)

    # ── Event handlers ────────────────────────────────────────

    def _on_select(self, _event) -> None:
        sel = self._tree.selection()
        if not sel:
            return
        book_id = int(self._tree.item(sel[0])["values"][0])
        from app.models.book import BookModel
        book = BookModel.get_by_id(book_id)
        if book:
            self._fill_form(book)

    def _add(self) -> None:
        e = self._entries
        ok, msg = LibraryService.add_book(
            e["title"].get(), e["author"].get(),
            e["isbn"].get(), e["genre"].get() or "General",
            e["copies"].get() or "1"
        )
        self._set_message(msg, ok)
        if ok:
            self._clear_form()
            self._refresh()

    def _update(self) -> None:
        if not self._selected_id:
            self._set_message("Select a book from the table first.", False)
            return
        e = self._entries
        ok, msg = LibraryService.update_book(
            self._selected_id,
            e["title"].get(), e["author"].get(),
            e["isbn"].get(), e["genre"].get(),
            e["copies"].get()
        )
        self._set_message(msg, ok)
        if ok:
            self._refresh()

    def _delete(self) -> None:
        if not self._selected_id:
            self._set_message("Select a book first.", False)
            return
        if messagebox.askyesno("Delete", "Delete this book?"):
            ok, msg = LibraryService.remove_book(self._selected_id)
            self._set_message(msg, ok)
            if ok:
                self._clear_form()
                self._refresh()
