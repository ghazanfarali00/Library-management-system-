"""
members.py - Member registration and management tab.
"""

import tkinter as tk
from tkinter import ttk, messagebox

from app.services.library import LibraryService
from app.utils.style import (
    BG_CARD, DANGER, SUCCESS, PAD_L, PAD_M, PAD_S,
    FONT_LABEL, scrolled_tree, populate_tree,
)


class MembersTab:
    COLUMNS = ("id", "name", "email", "phone", "address")
    HEADINGS = ("ID", "Name", "Email", "Phone", "Address")
    WIDTHS   = (40, 180, 200, 120, 240)

    def __init__(self, notebook: ttk.Notebook):
        self.frame = ttk.Frame(notebook)
        notebook.add(self.frame, text="  👤 Members  ")
        self._selected_id = None
        self._build_ui()
        self._refresh()

    def _build_ui(self) -> None:
        left = ttk.Frame(self.frame, style="Card.TFrame", width=320)
        left.pack(side="left", fill="y", padx=(PAD_M, 0), pady=PAD_M)
        left.pack_propagate(False)
        left.columnconfigure(1, weight=1)

        ttk.Label(left, text="Member Details", style="Title.TLabel",
                  background=BG_CARD).grid(
            row=0, column=0, columnspan=2, padx=PAD_M, pady=(PAD_L, PAD_M), sticky="w"
        )

        fields = [
            ("Name *", "name"), ("Email *", "email"),
            ("Phone", "phone"), ("Address", "address"),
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
        self._lbl_msg.grid(row=9, column=0, columnspan=2, padx=PAD_M, pady=PAD_S)

        btn_frame = ttk.Frame(left, style="Card.TFrame")
        btn_frame.grid(row=10, column=0, columnspan=2,
                       sticky="ew", padx=PAD_M, pady=PAD_M)
        btn_frame.columnconfigure((0, 1), weight=1)

        ttk.Button(btn_frame, text="Register",
                   style="Accent.TButton",
                   command=self._add).grid(row=0, column=0, sticky="ew", padx=(0, 4))
        ttk.Button(btn_frame, text="Update",
                   style="Ghost.TButton",
                   command=self._update).grid(row=0, column=1, sticky="ew")
        ttk.Button(btn_frame, text="Remove",
                   style="Danger.TButton",
                   command=self._delete).grid(row=1, column=0, columnspan=2,
                                              sticky="ew", pady=(PAD_S, 0))
        ttk.Button(btn_frame, text="Clear",
                   style="Ghost.TButton",
                   command=self._clear_form).grid(row=2, column=0, columnspan=2,
                                                  sticky="ew", pady=(PAD_S, 0))

        right = ttk.Frame(self.frame)
        right.pack(side="right", fill="both", expand=True, padx=PAD_M, pady=PAD_M)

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

    def _set_message(self, text, ok=True):
        self._lbl_msg.config(text=text, foreground=SUCCESS if ok else DANGER)

    def _clear_form(self):
        for e in self._entries.values():
            e.delete(0, "end")
        self._selected_id = None
        self._lbl_msg.config(text="")

    def _fill_form(self, member):
        self._clear_form()
        self._selected_id = member.id
        self._entries["name"].insert(0, member.name)
        self._entries["email"].insert(0, member.email)
        self._entries["phone"].insert(0, member.phone)
        self._entries["address"].insert(0, member.address)

    def _refresh(self):
        query = self._search_var.get().strip()
        members = LibraryService.search_members(query) if query else LibraryService.get_all_members()
        rows = [(m.id, m.name, m.email, m.phone, m.address) for m in members]
        populate_tree(self._tree, rows)

    def _on_select(self, _event):
        sel = self._tree.selection()
        if not sel:
            return
        mid = int(self._tree.item(sel[0])["values"][0])
        from app.models.member import MemberModel
        m = MemberModel.get_by_id(mid)
        if m:
            self._fill_form(m)

    def _add(self):
        e = self._entries
        ok, msg = LibraryService.register_member(
            e["name"].get(), e["email"].get(),
            e["phone"].get(), e["address"].get()
        )
        self._set_message(msg, ok)
        if ok:
            self._clear_form()
            self._refresh()

    def _update(self):
        if not self._selected_id:
            self._set_message("Select a member first.", False)
            return
        e = self._entries
        ok, msg = LibraryService.update_member(
            self._selected_id,
            e["name"].get(), e["email"].get(),
            e["phone"].get(), e["address"].get()
        )
        self._set_message(msg, ok)
        if ok:
            self._refresh()

    def _delete(self):
        if not self._selected_id:
            self._set_message("Select a member first.", False)
            return
        if messagebox.askyesno("Remove", "Remove this member?"):
            ok, msg = LibraryService.remove_member(self._selected_id)
            self._set_message(msg, ok)
            if ok:
                self._clear_form()
                self._refresh()
