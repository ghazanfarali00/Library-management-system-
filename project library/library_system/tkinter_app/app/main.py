"""
main.py - Application entry point.
Initialises the database and launches the login window.
"""

import sys
import os

# Ensure the package root is on sys.path when run directly
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from app.models.database import initialize_database
from app.views.login import LoginWindow
from app.views.dashboard import DashboardWindow


def start_dashboard() -> None:
    """Callback invoked after successful login."""
    win = DashboardWindow()
    win.run()


def main() -> None:
    """Bootstrap the application."""
    initialize_database()
    login = LoginWindow(on_success_callback=start_dashboard)
    login.run()


if __name__ == "__main__":
    main()
