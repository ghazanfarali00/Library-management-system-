"""
library.py - Core library business-logic service.
Orchestrates models and enforces business rules.
"""

from typing import List, Tuple
from app.models.book import Book, BookModel
from app.models.member import Member, MemberModel
from app.models.lending import Lending, LendingModel
from app.utils.validators import (
    validate_non_empty, validate_isbn, validate_email,
    validate_phone, validate_positive_int,
)


class LibraryService:
    """High-level operations that coordinate multiple models."""

    # ── Book operations ───────────────────────────────────────

    @staticmethod
    def add_book(title: str, author: str, isbn: str,
                 genre: str, copies: str) -> Tuple[bool, str]:
        for field, name in [(title, "Title"), (author, "Author"), (genre, "Genre")]:
            ok, msg = validate_non_empty(field, name)
            if not ok:
                return False, msg

        ok, msg = validate_isbn(isbn)
        if not ok:
            return False, msg

        ok, msg = validate_positive_int(copies, "Copies")
        if not ok:
            return False, msg

        try:
            book = BookModel.create(title, author, isbn, genre, int(copies))
            return True, f'Book "{book.title}" added (ID {book.id}).'
        except Exception as exc:
            if "UNIQUE" in str(exc):
                return False, "A book with this ISBN already exists."
            return False, str(exc)

    @staticmethod
    def update_book(book_id: int, title: str, author: str, isbn: str,
                    genre: str, copies: str) -> Tuple[bool, str]:
        for field, name in [(title, "Title"), (author, "Author")]:
            ok, msg = validate_non_empty(field, name)
            if not ok:
                return False, msg

        ok, msg = validate_positive_int(copies, "Copies")
        if not ok:
            return False, msg

        try:
            success = BookModel.update(book_id, title, author, isbn, genre, int(copies))
            if success:
                return True, "Book updated successfully."
            return False, "Book not found."
        except Exception as exc:
            if "UNIQUE" in str(exc):
                return False, "Another book with this ISBN exists."
            return False, str(exc)

    @staticmethod
    def remove_book(book_id: int) -> Tuple[bool, str]:
        # Cannot remove a book that is currently lent out
        active = [l for l in LendingModel.get_active() if l.book_id == book_id]
        if active:
            return False, "Cannot remove: book has active lendings."
        success = BookModel.delete(book_id)
        return (True, "Book removed.") if success else (False, "Book not found.")

    @staticmethod
    def get_all_books() -> List[Book]:
        return BookModel.get_all()

    @staticmethod
    def search_books(query: str) -> List[Book]:
        return BookModel.search(query)

    # ── Member operations ─────────────────────────────────────

    @staticmethod
    def register_member(name: str, email: str,
                        phone: str = "", address: str = "") -> Tuple[bool, str]:
        ok, msg = validate_non_empty(name, "Name")
        if not ok:
            return False, msg

        ok, msg = validate_email(email)
        if not ok:
            return False, msg

        ok, msg = validate_phone(phone)
        if not ok:
            return False, msg

        try:
            member = MemberModel.create(name, email, phone, address)
            return True, f'Member "{member.name}" registered (ID {member.id}).'
        except Exception as exc:
            if "UNIQUE" in str(exc):
                return False, "A member with this email already exists."
            return False, str(exc)

    @staticmethod
    def update_member(member_id: int, name: str, email: str,
                      phone: str = "", address: str = "") -> Tuple[bool, str]:
        ok, msg = validate_non_empty(name, "Name")
        if not ok:
            return False, msg

        ok, msg = validate_email(email)
        if not ok:
            return False, msg

        try:
            success = MemberModel.update(member_id, name, email, phone, address)
            return (True, "Member updated.") if success else (False, "Member not found.")
        except Exception as exc:
            if "UNIQUE" in str(exc):
                return False, "Another member with this email exists."
            return False, str(exc)

    @staticmethod
    def remove_member(member_id: int) -> Tuple[bool, str]:
        active = [l for l in LendingModel.get_active() if l.member_id == member_id]
        if active:
            return False, "Cannot remove: member has unreturned books."
        success = MemberModel.delete(member_id)
        return (True, "Member removed.") if success else (False, "Member not found.")

    @staticmethod
    def get_all_members() -> List[Member]:
        return MemberModel.get_all()

    @staticmethod
    def search_members(query: str) -> List[Member]:
        return MemberModel.search(query)

    # ── Lending operations ────────────────────────────────────

    @staticmethod
    def lend_book(book_id: int, member_id: int,
                  due_days: int = 14) -> Tuple[bool, str]:
        book = BookModel.get_by_id(book_id)
        if not book:
            return False, "Book not found."
        if book.available_copies < 1:
            return False, "No copies available for lending."

        member = MemberModel.get_by_id(member_id)
        if not member:
            return False, "Member not found."

        # Prevent lending the same book twice to same member
        active = [l for l in LendingModel.get_active()
                  if l.book_id == book_id and l.member_id == member_id]
        if active:
            return False, "Member already has this book on loan."

        BookModel.decrement_available(book_id)
        lending = LendingModel.create(book_id, member_id, due_days)
        return True, f'Book lent. Due date: {lending.due_date}.'

    @staticmethod
    def return_book(lending_id: int) -> Tuple[bool, str, float]:
        """
        Returns (success, message, fine_amount).
        """
        lending = LendingModel.get_by_id(lending_id)
        if not lending:
            return False, "Lending record not found.", 0.0
        if lending.returned_at:
            return False, "Book already returned.", 0.0

        fine = LendingModel.return_book(lending_id)
        BookModel.increment_available(lending.book_id)
        msg = f"Book returned."
        if fine > 0:
            msg += f" Fine owed: PKR {fine:.2f}"
        return True, msg, fine

    @staticmethod
    def get_active_lendings() -> List[Lending]:
        return LendingModel.get_active()

    @staticmethod
    def get_all_lendings() -> List[Lending]:
        return LendingModel.get_all()

    @staticmethod
    def get_overdue_lendings() -> List[Lending]:
        return LendingModel.get_overdue()

    @staticmethod
    def mark_fine_paid(lending_id: int) -> Tuple[bool, str]:
        success = LendingModel.mark_fine_paid(lending_id)
        return (True, "Fine marked as paid.") if success else (False, "Record not found.")

    # ── Inventory / Reports ───────────────────────────────────

    @staticmethod
    def inventory_summary() -> dict:
        books = BookModel.get_all()
        total_books = len(books)
        total_copies = sum(b.total_copies for b in books)
        available = sum(b.available_copies for b in books)
        lent_out = total_copies - available

        members = MemberModel.get_all()
        active_lendings = LendingModel.get_active()
        overdue = LendingModel.get_overdue()
        total_fine = sum(
            LendingModel.calculate_fine(l.id) for l in overdue
        )
        return {
            "total_books": total_books,
            "total_copies": total_copies,
            "available_copies": available,
            "lent_out": lent_out,
            "total_members": len(members),
            "active_lendings": len(active_lendings),
            "overdue_lendings": len(overdue),
            "total_fine_owed": total_fine,
        }
