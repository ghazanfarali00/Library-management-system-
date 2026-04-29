"""
member.py - Member data model
Encapsulates all library-member CRUD operations.
"""

from dataclasses import dataclass
from typing import List, Optional
from .database import get_connection


@dataclass
class Member:
    id: int
    name: str
    email: str
    phone: str
    address: str


class MemberModel:
    """CRUD operations for the members table."""

    @staticmethod
    def _row_to_member(row) -> Member:
        return Member(
            id=row["id"],
            name=row["name"],
            email=row["email"],
            phone=row["phone"] or "",
            address=row["address"] or "",
        )

    @staticmethod
    def create(name: str, email: str, phone: str = "", address: str = "") -> Member:
        """Insert a new member and return it."""
        with get_connection() as conn:
            cursor = conn.execute(
                "INSERT INTO members (name, email, phone, address) VALUES (?, ?, ?, ?)",
                (name.strip(), email.strip().lower(), phone.strip(), address.strip())
            )
            conn.commit()
            return MemberModel.get_by_id(cursor.lastrowid)

    @staticmethod
    def get_all() -> List[Member]:
        """Return all members ordered by name."""
        with get_connection() as conn:
            rows = conn.execute("SELECT * FROM members ORDER BY name").fetchall()
        return [MemberModel._row_to_member(r) for r in rows]

    @staticmethod
    def get_by_id(member_id: int) -> Optional[Member]:
        """Return a single member by primary key."""
        with get_connection() as conn:
            row = conn.execute(
                "SELECT * FROM members WHERE id = ?", (member_id,)
            ).fetchone()
        return MemberModel._row_to_member(row) if row else None

    @staticmethod
    def search(query: str) -> List[Member]:
        """Search by name or email."""
        pattern = f"%{query}%"
        with get_connection() as conn:
            rows = conn.execute(
                "SELECT * FROM members WHERE name LIKE ? OR email LIKE ? ORDER BY name",
                (pattern, pattern)
            ).fetchall()
        return [MemberModel._row_to_member(r) for r in rows]

    @staticmethod
    def update(member_id: int, name: str, email: str,
               phone: str = "", address: str = "") -> bool:
        """Update member fields. Returns True on success."""
        with get_connection() as conn:
            cursor = conn.execute(
                "UPDATE members SET name=?, email=?, phone=?, address=? WHERE id=?",
                (name.strip(), email.strip().lower(), phone.strip(), address.strip(), member_id)
            )
            conn.commit()
            return cursor.rowcount > 0

    @staticmethod
    def delete(member_id: int) -> bool:
        """Delete a member. Returns True on success."""
        with get_connection() as conn:
            cursor = conn.execute("DELETE FROM members WHERE id = ?", (member_id,))
            conn.commit()
            return cursor.rowcount > 0
