"""
conftest.py - Shared test configuration.
Patches the database path to use an in-memory SQLite database
so tests never touch the real library.db file.
"""

import sys
import os
import sqlite3
import pytest

# Ensure app package is importable
sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))


@pytest.fixture(autouse=True)
def in_memory_db(monkeypatch, tmp_path):
    """
    Redirect all database calls to a fresh temporary SQLite file
    for the duration of each test.
    """
    db_file = tmp_path / "test_library.db"

    import app.models.database as db_module
    monkeypatch.setattr(db_module, "DB_PATH", db_file)

    # Initialise schema
    from app.models.database import initialize_database
    initialize_database()

    yield db_file
