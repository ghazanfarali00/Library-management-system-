"""
lending.py - Lending/Return data model
Tracks which member has which book and computes fines.
"""

from dataclasses import dataclass
from typing import List, Optional
from datetime import date, datetime
from .database import get_connection

FINE_PER_DAY = 5.0  # PKR per overdue day


@dataclass
class Lending:
    id: int
    book_id: int
    member_id: int
    book_title: str
    member_name: str
    lent_at: str
    due_date: str
    returned_at: Optional[str]
    fine_amount: float
    fine_paid: bool


class LendingModel:
    """CRUD operations for the lendings table."""

    @staticmethod
    def _row_to_lending(row) -> Lending:
        return Lending(
            id=row["id"],
            book_id=row["book_id"],
            member_id=row["member_id"],
            book_title=row["book_title"],
            member_name=row["member_name"],
            lent_at=row["lent_at"],
            due_date=row["due_date"],
            returned_at=row["returned_at"],
            fine_amount=row["fine_amount"] or 0.0,
            fine_paid=bool(row["fine_paid"]),
        )

    @staticmethod
    def create(book_id: int, member_id: int, due_days: int = 14) -> Lending:
        """Record a new lending transaction."""
        with get_connection() as conn:
            cursor = conn.execute(
                """INSERT INTO lendings (book_id, member_id, due_date)
                   VALUES (?, ?, date('now', ?))""",
                (book_id, member_id, f"+{due_days} days")
            )
            conn.commit()
            return LendingModel.get_by_id(cursor.lastrowid)

    @staticmethod
    def get_by_id(lending_id: int) -> Optional[Lending]:
        """Return full lending record with book title and member name."""
        with get_connection() as conn:
            row = conn.execute(
                """SELECT l.*, b.title AS book_title, m.name AS member_name
                   FROM lendings l
                   JOIN books b ON b.id = l.book_id
                   JOIN members m ON m.id = l.member_id
                   WHERE l.id = ?""",
                (lending_id,)
            ).fetchone()
        return LendingModel._row_to_lending(row) if row else None

    @staticmethod
    def get_active() -> List[Lending]:
        """Return all unreturned lendings."""
        with get_connection() as conn:
            rows = conn.execute(
                """SELECT l.*, b.title AS book_title, m.name AS member_name
                   FROM lendings l
                   JOIN books b ON b.id = l.book_id
                   JOIN members m ON m.id = l.member_id
                   WHERE l.returned_at IS NULL
                   ORDER BY l.due_date""",
            ).fetchall()
        return [LendingModel._row_to_lending(r) for r in rows]

    @staticmethod
    def get_all() -> List[Lending]:
        """Return all lending records (history)."""
        with get_connection() as conn:
            rows = conn.execute(
                """SELECT l.*, b.title AS book_title, m.name AS member_name
                   FROM lendings l
                   JOIN books b ON b.id = l.book_id
                   JOIN members m ON m.id = l.member_id
                   ORDER BY l.lent_at DESC""",
            ).fetchall()
        return [LendingModel._row_to_lending(r) for r in rows]

    @staticmethod
    def get_by_member(member_id: int) -> List[Lending]:
        """Return all lendings for a specific member."""
        with get_connection() as conn:
            rows = conn.execute(
                """SELECT l.*, b.title AS book_title, m.name AS member_name
                   FROM lendings l
                   JOIN books b ON b.id = l.book_id
                   JOIN members m ON m.id = l.member_id
                   WHERE l.member_id = ?
                   ORDER BY l.lent_at DESC""",
                (member_id,)
            ).fetchall()
        return [LendingModel._row_to_lending(r) for r in rows]

    @staticmethod
    def return_book(lending_id: int) -> float:
        """
        Mark a lending as returned, compute fine, update record.
        Returns fine amount owed.
        """
        fine = LendingModel.calculate_fine(lending_id)
        with get_connection() as conn:
            conn.execute(
                """UPDATE lendings
                   SET returned_at = date('now'), fine_amount = ?
                   WHERE id = ? AND returned_at IS NULL""",
                (fine, lending_id)
            )
            conn.commit()
        return fine

    @staticmethod
    def mark_fine_paid(lending_id: int) -> bool:
        """Mark fine as paid."""
        with get_connection() as conn:
            cursor = conn.execute(
                "UPDATE lendings SET fine_paid = 1 WHERE id = ?", (lending_id,)
            )
            conn.commit()
            return cursor.rowcount > 0

    @staticmethod
    def calculate_fine(lending_id: int) -> float:
        """Calculate overdue fine for a lending (even before return)."""
        with get_connection() as conn:
            row = conn.execute(
                "SELECT due_date, returned_at FROM lendings WHERE id = ?",
                (lending_id,)
            ).fetchone()
        if not row:
            return 0.0
        check_date = row["returned_at"] or date.today().isoformat()
        due = datetime.strptime(row["due_date"], "%Y-%m-%d").date()
        ret = datetime.strptime(check_date, "%Y-%m-%d").date()
        overdue_days = (ret - due).days
        return max(0.0, overdue_days * FINE_PER_DAY)

    @staticmethod
    def get_overdue() -> List[Lending]:
        """Return all overdue active lendings."""
        with get_connection() as conn:
            rows = conn.execute(
                """SELECT l.*, b.title AS book_title, m.name AS member_name
                   FROM lendings l
                   JOIN books b ON b.id = l.book_id
                   JOIN members m ON m.id = l.member_id
                   WHERE l.returned_at IS NULL AND l.due_date < date('now')
                   ORDER BY l.due_date""",
            ).fetchall()
        return [LendingModel._row_to_lending(r) for r in rows]
