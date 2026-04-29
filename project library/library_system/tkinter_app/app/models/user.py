"""
user.py - Admin/User data model
Encapsulates all admin-related database operations.
"""

from dataclasses import dataclass
from typing import Optional
from .database import get_connection


@dataclass
class Admin:
    id: int
    username: str
    password: str


class AdminModel:
    """CRUD operations for the admins table."""

    @staticmethod
    def find_by_username(username: str) -> Optional[Admin]:
        """Return Admin if username exists, else None."""
        with get_connection() as conn:
            row = conn.execute(
                "SELECT * FROM admins WHERE username = ?", (username,)
            ).fetchone()
        if row:
            return Admin(id=row["id"], username=row["username"], password=row["password"])
        return None

    @staticmethod
    def create(username: str, password: str) -> Admin:
        """Insert a new admin record and return the created Admin."""
        with get_connection() as conn:
            cursor = conn.execute(
                "INSERT INTO admins (username, password) VALUES (?, ?)",
                (username, password)
            )
            conn.commit()
            return Admin(id=cursor.lastrowid, username=username, password=password)

    @staticmethod
    def update_password(username: str, new_password: str) -> bool:
        """Update password for the given username. Returns True on success."""
        with get_connection() as conn:
            cursor = conn.execute(
                "UPDATE admins SET password = ? WHERE username = ?",
                (new_password, username)
            )
            conn.commit()
            return cursor.rowcount > 0

    @staticmethod
    def delete(username: str) -> bool:
        """Delete an admin by username. Returns True on success."""
        with get_connection() as conn:
            cursor = conn.execute(
                "DELETE FROM admins WHERE username = ?", (username,)
            )
            conn.commit()
            return cursor.rowcount > 0
