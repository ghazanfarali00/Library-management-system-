"""
book.py - Book data model
Encapsulates all book-related database CRUD operations.
"""

from dataclasses import dataclass
from typing import List, Optional
from .database import get_connection


@dataclass
class Book:
    id: int
    title: str
    author: str
    isbn: str
    genre: str
    total_copies: int
    available_copies: int


class BookModel:
    """CRUD operations for the books table."""

    @staticmethod
    def _row_to_book(row) -> Book:
        return Book(
            id=row["id"],
            title=row["title"],
            author=row["author"],
            isbn=row["isbn"],
            genre=row["genre"],
            total_copies=row["total_copies"],
            available_copies=row["available_copies"],
        )

    @staticmethod
    def create(title: str, author: str, isbn: str,
               genre: str = "General", copies: int = 1) -> Book:
        """Insert a new book and return it."""
        with get_connection() as conn:
            cursor = conn.execute(
                """INSERT INTO books (title, author, isbn, genre, total_copies, available_copies)
                   VALUES (?, ?, ?, ?, ?, ?)""",
                (title.strip(), author.strip(), isbn.strip(), genre.strip(), copies, copies)
            )
            conn.commit()
            return BookModel.get_by_id(cursor.lastrowid)

    @staticmethod
    def get_all() -> List[Book]:
        """Return all books ordered by title."""
        with get_connection() as conn:
            rows = conn.execute("SELECT * FROM books ORDER BY title").fetchall()
        return [BookModel._row_to_book(r) for r in rows]

    @staticmethod
    def get_by_id(book_id: int) -> Optional[Book]:
        """Return a single book by primary key."""
        with get_connection() as conn:
            row = conn.execute("SELECT * FROM books WHERE id = ?", (book_id,)).fetchone()
        return BookModel._row_to_book(row) if row else None

    @staticmethod
    def search(query: str) -> List[Book]:
        """Full-text search across title, author, and ISBN."""
        pattern = f"%{query}%"
        with get_connection() as conn:
            rows = conn.execute(
                """SELECT * FROM books
                   WHERE title LIKE ? OR author LIKE ? OR isbn LIKE ?
                   ORDER BY title""",
                (pattern, pattern, pattern)
            ).fetchall()
        return [BookModel._row_to_book(r) for r in rows]

    @staticmethod
    def update(book_id: int, title: str, author: str,
               isbn: str, genre: str, copies: int) -> bool:
        """Update book fields. Returns True on success."""
        with get_connection() as conn:
            # Recalculate available copies when total changes
            current = conn.execute(
                "SELECT total_copies, available_copies FROM books WHERE id = ?",
                (book_id,)
            ).fetchone()
            if not current:
                return False
            lent = current["total_copies"] - current["available_copies"]
            new_available = max(0, copies - lent)
            cursor = conn.execute(
                """UPDATE books SET title=?, author=?, isbn=?, genre=?,
                   total_copies=?, available_copies=? WHERE id=?""",
                (title.strip(), author.strip(), isbn.strip(),
                 genre.strip(), copies, new_available, book_id)
            )
            conn.commit()
            return cursor.rowcount > 0

    @staticmethod
    def delete(book_id: int) -> bool:
        """Delete a book. Returns True on success."""
        with get_connection() as conn:
            cursor = conn.execute("DELETE FROM books WHERE id = ?", (book_id,))
            conn.commit()
            return cursor.rowcount > 0

    @staticmethod
    def decrement_available(book_id: int) -> bool:
        """Reduce available_copies by 1 when a book is lent out."""
        with get_connection() as conn:
            cursor = conn.execute(
                """UPDATE books SET available_copies = available_copies - 1
                   WHERE id = ? AND available_copies > 0""",
                (book_id,)
            )
            conn.commit()
            return cursor.rowcount > 0

    @staticmethod
    def increment_available(book_id: int) -> bool:
        """Increase available_copies by 1 when a book is returned."""
        with get_connection() as conn:
            cursor = conn.execute(
                """UPDATE books SET available_copies = available_copies + 1
                   WHERE id = ? AND available_copies < total_copies""",
                (book_id,)
            )
            conn.commit()
            return cursor.rowcount > 0
