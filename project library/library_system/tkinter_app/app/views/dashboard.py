"""
dashboard.py - Main application window.
Hosts all functional tabs in a ttk.Notebook.
"""

import tkinter as tk
from tkinter import ttk, messagebox

from app.services.auth import AuthService
from app.services.library import LibraryService
from app.utils.style import (
    apply_dark_theme, BG_DARK, BG_CARD, BG_INPUT,
    ACCENT, SUCCESS, DANGER, WARNING,
    TEXT_WHITE, TEXT_DIM, TEXT_MAIN,
    PAD_L, PAD_M, PAD_S,
    FONT_HEAD, FONT_TITLE, FONT_LABEL, FONT_SMALL,
    scrolled_tree, populate_tree, labelled_entry,
)


class DashboardWindow:
    """Main application window shown after successful login."""

    def __init__(self):
        self._build_window()

    # ── Window setup ──────────────────────────────────────────

    def _build_window(self) -> None:
        self.root = tk.Tk()
        self.root.title("LibrarySys — Dashboard")
        self.root.state("zoomed")          # start maximised
        apply_dark_theme(self.root)
        self.root.configure(bg=BG_DARK)
        self._build_ui()

    def _build_ui(self) -> None:
        self._build_topbar()
        notebook = ttk.Notebook(self.root)
        notebook.pack(fill="both", expand=True, padx=PAD_M, pady=(0, PAD_M))

        from app.views.books import BooksTab
        from app.views.members import MembersTab
        from app.views.lending import LendingTab
        from app.views.returns import ReturnsTab
        from app.views.inventory import InventoryTab
        from app.views.fines import FinesTab

        BooksTab(notebook)
        MembersTab(notebook)
        LendingTab(notebook)
        ReturnsTab(notebook)
        InventoryTab(notebook)
        FinesTab(notebook)

    def _build_topbar(self) -> None:
        bar = tk.Frame(self.root, bg=BG_CARD, height=56)
        bar.pack(fill="x")
        bar.pack_propagate(False)

        # Logo
        tk.Label(bar, text="📚  LibrarySys",
                 bg=BG_CARD, fg=TEXT_WHITE,
                 font=("Segoe UI", 14, "bold")).pack(side="left", padx=PAD_L)

        # User info
        user = AuthService.current_user()
        tk.Label(bar, text=f"Logged in as  {user.username}",
                 bg=BG_CARD, fg=TEXT_DIM, font=FONT_SMALL).pack(side="right", padx=PAD_M)

        tk.Button(bar, text="Logout",
                  bg=DANGER, fg=TEXT_WHITE, relief="flat",
                  font=("Segoe UI", 9, "bold"),
                  padx=PAD_M, pady=4,
                  command=self._logout).pack(side="right", padx=PAD_M, pady=10)

    def _logout(self) -> None:
        if messagebox.askyesno("Logout", "Are you sure you want to logout?"):
            AuthService.logout()
            self.root.destroy()
            # Re-launch login
            from app.views.login import LoginWindow
            from app.main import start_dashboard
            win = LoginWindow(start_dashboard)
            win.run()

    def run(self) -> None:
        self.root.mainloop()
