"""
database.py - Core database layer for Library Management System
Handles SQLite connection, schema creation, and raw query execution.
"""

import sqlite3
import os
from pathlib import Path


DB_PATH = Path(__file__).resolve().parent.parent.parent / "library.db"


def get_connection() -> sqlite3.Connection:
    """Return a new SQLite connection with row_factory set."""
    conn = sqlite3.connect(str(DB_PATH))
    conn.row_factory = sqlite3.Row
    conn.execute("PRAGMA foreign_keys = ON")
    return conn


def initialize_database() -> None:
    """Create all tables if they do not exist."""
    with get_connection() as conn:
        cursor = conn.cursor()

        cursor.executescript("""
            CREATE TABLE IF NOT EXISTS admins (
                id        INTEGER PRIMARY KEY AUTOINCREMENT,
                username  TEXT    NOT NULL UNIQUE,
                password  TEXT    NOT NULL,
                created_at DATETIME DEFAULT CURRENT_TIMESTAMP
            );

            CREATE TABLE IF NOT EXISTS books (
                id            INTEGER PRIMARY KEY AUTOINCREMENT,
                title         TEXT    NOT NULL,
                author        TEXT    NOT NULL,
                isbn          TEXT    NOT NULL UNIQUE,
                genre         TEXT    DEFAULT 'General',
                total_copies  INTEGER NOT NULL DEFAULT 1,
                available_copies INTEGER NOT NULL DEFAULT 1,
                added_at      DATETIME DEFAULT CURRENT_TIMESTAMP
            );

            CREATE TABLE IF NOT EXISTS members (
                id            INTEGER PRIMARY KEY AUTOINCREMENT,
                name          TEXT    NOT NULL,
                email         TEXT    NOT NULL UNIQUE,
                phone         TEXT,
                address       TEXT,
                registered_at DATETIME DEFAULT CURRENT_TIMESTAMP
            );

            CREATE TABLE IF NOT EXISTS lendings (
                id            INTEGER PRIMARY KEY AUTOINCREMENT,
                book_id       INTEGER NOT NULL REFERENCES books(id),
                member_id     INTEGER NOT NULL REFERENCES members(id),
                lent_at       DATE    NOT NULL DEFAULT (date('now')),
                due_date      DATE    NOT NULL DEFAULT (date('now', '+14 days')),
                returned_at   DATE,
                fine_amount   REAL    DEFAULT 0.0,
                fine_paid     INTEGER DEFAULT 0
            );
        """)

        # Seed default admin if none exists
        cursor.execute("SELECT COUNT(*) FROM admins")
        if cursor.fetchone()[0] == 0:
            cursor.execute(
                "INSERT INTO admins (username, password) VALUES (?, ?)",
                ("admin", "admin123")
            )
        conn.commit()
