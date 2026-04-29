"""
login.py - Login window.
First screen the user sees; validates credentials via AuthService.
"""

import tkinter as tk
from tkinter import ttk, messagebox

from app.services.auth import AuthService
from app.utils.style import (
    apply_dark_theme, BG_DARK, BG_CARD, ACCENT, TEXT_WHITE,
    TEXT_DIM, PAD_L, PAD_M, PAD_S,
    FONT_HEAD, FONT_LABEL, FONT_SMALL,
)


class LoginWindow:
    """Standalone login window."""

    def __init__(self, on_success_callback):
        self.on_success = on_success_callback
        self._build_window()

    # ── Construction ──────────────────────────────────────────

    def _build_window(self) -> None:
        self.root = tk.Tk()
        self.root.title("LibrarySys — Login")
        self.root.resizable(False, False)
        self._center_window(420, 520)
        apply_dark_theme(self.root)
        self.root.configure(bg=BG_DARK)
        self._build_ui()

    def _center_window(self, w: int, h: int) -> None:
        sw = self.root.winfo_screenwidth()
        sh = self.root.winfo_screenheight()
        x = (sw - w) // 2
        y = (sh - h) // 2
        self.root.geometry(f"{w}x{h}+{x}+{y}")

    def _build_ui(self) -> None:
        outer = ttk.Frame(self.root)
        outer.pack(fill="both", expand=True, padx=PAD_L, pady=PAD_L)

        # ── Branding ──────────────────────────────────────────
        brand_frame = ttk.Frame(outer)
        brand_frame.pack(pady=(PAD_L, PAD_M))

        icon_canvas = tk.Canvas(brand_frame, width=64, height=64,
                                bg=BG_DARK, highlightthickness=0)
        icon_canvas.pack()
        icon_canvas.create_oval(4, 4, 60, 60, fill=ACCENT, outline="")
        icon_canvas.create_text(32, 32, text="📚", font=("Segoe UI Emoji", 22))

        ttk.Label(outer, text="LibrarySys", style="Head.TLabel").pack()
        ttk.Label(outer, text="Library Management System",
                  style="Dim.TLabel").pack(pady=(2, PAD_L))

        # ── Card ──────────────────────────────────────────────
        card = ttk.Frame(outer, style="Card.TFrame")
        card.pack(fill="x", padx=PAD_S, pady=PAD_S, ipady=PAD_L)
        card.columnconfigure(1, weight=1)

        ttk.Label(card, text="Username", style="Card.TLabel").grid(
            row=0, column=0, columnspan=2, sticky="w",
            padx=PAD_M, pady=(PAD_M, 2)
        )
        self.entry_user = ttk.Entry(card, width=30)
        self.entry_user.grid(row=1, column=0, columnspan=2,
                             sticky="ew", padx=PAD_M, pady=(0, PAD_M))

        ttk.Label(card, text="Password", style="Card.TLabel").grid(
            row=2, column=0, columnspan=2, sticky="w", padx=PAD_M, pady=(0, 2)
        )
        self.entry_pass = ttk.Entry(card, show="•", width=30)
        self.entry_pass.grid(row=3, column=0, columnspan=2,
                             sticky="ew", padx=PAD_M, pady=(0, PAD_M))

        self.lbl_error = ttk.Label(card, text="", style="Danger.TLabel",
                                   background=BG_CARD)
        self.lbl_error.grid(row=4, column=0, columnspan=2, padx=PAD_M)

        btn_login = ttk.Button(card, text="Sign In",
                               style="Accent.TButton",
                               command=self._attempt_login)
        btn_login.grid(row=5, column=0, columnspan=2,
                       sticky="ew", padx=PAD_M, pady=PAD_M)

        # ── Footer ────────────────────────────────────────────
        ttk.Label(outer, text="Default: admin / admin123",
                  style="Dim.TLabel").pack(pady=PAD_S)

        # Bind Enter key
        self.root.bind("<Return>", lambda _: self._attempt_login())
        self.entry_user.focus_set()

    # ── Handlers ──────────────────────────────────────────────

    def _attempt_login(self) -> None:
        username = self.entry_user.get().strip()
        password = self.entry_pass.get()

        success, message = AuthService.login(username, password)
        if success:
            self.root.destroy()
            self.on_success()
        else:
            self.lbl_error.config(text=message)
            self.entry_pass.delete(0, "end")

    def run(self) -> None:
        self.root.mainloop()
