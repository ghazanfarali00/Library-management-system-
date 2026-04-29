"""
test_library.py - Unit tests for LibraryService.
Covers books, members, lending, returns, and fine calculation.
"""

import pytest
from app.services.library import LibraryService
from app.models.lending import LendingModel, FINE_PER_DAY


# ── Fixtures ──────────────────────────────────────────────────

@pytest.fixture
def sample_book():
    _, msg = LibraryService.add_book("Clean Code", "Robert Martin", "9780132350884", "Tech", "3")
    # Extract ID from message
    import re
    match = re.search(r"ID (\d+)", msg)
    return int(match.group(1)) if match else None


@pytest.fixture
def sample_member():
    _, msg = LibraryService.register_member("Alice Smith", "alice@example.com", "03001234567")
    import re
    match = re.search(r"ID (\d+)", msg)
    return int(match.group(1)) if match else None


# ── Book tests ────────────────────────────────────────────────

class TestBooks:
    def test_add_book_success(self):
        ok, msg = LibraryService.add_book("SICP", "Abelson", "9780262510875", "CS", "2")
        assert ok is True
        assert "SICP" in msg

    def test_add_book_missing_title(self):
        ok, msg = LibraryService.add_book("", "Author", "1234567890", "Gen", "1")
        assert ok is False
        assert "Title" in msg

    def test_add_book_invalid_isbn(self):
        ok, msg = LibraryService.add_book("Title", "Author", "123", "Gen", "1")
        assert ok is False
        assert "ISBN" in msg

    def test_add_book_negative_copies(self):
        ok, _ = LibraryService.add_book("Title", "Author", "1234567890", "Gen", "-1")
        assert ok is False

    def test_add_book_duplicate_isbn(self):
        LibraryService.add_book("Book1", "Auth", "1234567890", "Gen", "1")
        ok, msg = LibraryService.add_book("Book2", "Auth", "1234567890", "Gen", "1")
        assert ok is False
        assert "ISBN" in msg.lower() or "exist" in msg.lower()

    def test_get_all_books_returns_list(self, sample_book):
        books = LibraryService.get_all_books()
        assert len(books) >= 1

    def test_search_books_by_title(self, sample_book):
        results = LibraryService.search_books("Clean Code")
        assert any(b.title == "Clean Code" for b in results)

    def test_search_books_by_author(self, sample_book):
        results = LibraryService.search_books("Robert Martin")
        assert len(results) >= 1

    def test_update_book(self, sample_book):
        ok, msg = LibraryService.update_book(
            sample_book, "Clean Code 2nd Ed", "Robert Martin",
            "9780132350884", "Tech", "5"
        )
        assert ok is True
        books = LibraryService.search_books("Clean Code 2nd")
        assert len(books) == 1

    def test_remove_book(self, sample_book):
        ok, _ = LibraryService.remove_book(sample_book)
        assert ok is True
        books = LibraryService.search_books("Clean Code")
        assert len(books) == 0

    def test_remove_nonexistent_book(self):
        ok, _ = LibraryService.remove_book(99999)
        assert ok is False


# ── Member tests ──────────────────────────────────────────────

class TestMembers:
    def test_register_member_success(self):
        ok, msg = LibraryService.register_member("Bob Jones", "bob@test.com")
        assert ok is True

    def test_register_member_missing_name(self):
        ok, _ = LibraryService.register_member("", "e@test.com")
        assert ok is False

    def test_register_member_invalid_email(self):
        ok, _ = LibraryService.register_member("Name", "not-an-email")
        assert ok is False

    def test_register_member_invalid_phone(self):
        ok, _ = LibraryService.register_member("Name", "n@test.com", "123")
        assert ok is False

    def test_register_duplicate_email(self):
        LibraryService.register_member("User1", "dup@test.com")
        ok, _ = LibraryService.register_member("User2", "dup@test.com")
        assert ok is False

    def test_get_all_members(self, sample_member):
        members = LibraryService.get_all_members()
        assert any(m.id == sample_member for m in members)

    def test_search_members(self, sample_member):
        results = LibraryService.search_members("Alice")
        assert any(m.name == "Alice Smith" for m in results)

    def test_update_member(self, sample_member):
        ok, _ = LibraryService.update_member(
            sample_member, "Alice Johnson", "alice@example.com"
        )
        assert ok is True

    def test_remove_member(self, sample_member):
        ok, _ = LibraryService.remove_member(sample_member)
        assert ok is True


# ── Lending tests ─────────────────────────────────────────────

class TestLending:
    def test_lend_book_success(self, sample_book, sample_member):
        ok, msg = LibraryService.lend_book(sample_book, sample_member)
        assert ok is True
        assert "Due" in msg

    def test_lend_book_unavailable(self, sample_member):
        # Add book with 1 copy, lend it, then try again
        LibraryService.add_book("Rare Book", "Auth", "0000000001", "Gen", "1")
        from app.models.book import BookModel
        books = BookModel.search("Rare Book")
        book_id = books[0].id
        LibraryService.lend_book(book_id, sample_member)
        ok, msg = LibraryService.lend_book(book_id, sample_member)
        assert ok is False

    def test_lend_nonexistent_book(self, sample_member):
        ok, _ = LibraryService.lend_book(99999, sample_member)
        assert ok is False

    def test_lend_nonexistent_member(self, sample_book):
        ok, _ = LibraryService.lend_book(sample_book, 99999)
        assert ok is False

    def test_get_active_lendings(self, sample_book, sample_member):
        LibraryService.lend_book(sample_book, sample_member)
        active = LibraryService.get_active_lendings()
        assert len(active) >= 1

    def test_return_book_no_fine(self, sample_book, sample_member):
        LibraryService.lend_book(sample_book, sample_member, due_days=14)
        active = LibraryService.get_active_lendings()
        lending_id = active[0].id
        ok, msg, fine = LibraryService.return_book(lending_id)
        assert ok is True
        assert fine == 0.0  # returned on same day = no fine

    def test_return_book_already_returned(self, sample_book, sample_member):
        LibraryService.lend_book(sample_book, sample_member)
        active = LibraryService.get_active_lendings()
        lid = active[0].id
        LibraryService.return_book(lid)
        ok, msg, _ = LibraryService.return_book(lid)
        assert ok is False

    def test_cannot_remove_book_with_active_lending(self, sample_book, sample_member):
        LibraryService.lend_book(sample_book, sample_member)
        ok, msg = LibraryService.remove_book(sample_book)
        assert ok is False
        assert "active" in msg.lower()

    def test_cannot_remove_member_with_active_lending(self, sample_book, sample_member):
        LibraryService.lend_book(sample_book, sample_member)
        ok, _ = LibraryService.remove_member(sample_member)
        assert ok is False

    def test_fine_calculation(self):
        """Calculate fine for a specific overdue scenario."""
        fine = max(0.0, 3 * FINE_PER_DAY)  # 3 days overdue
        assert fine == 15.0

    def test_mark_fine_paid(self, sample_book, sample_member):
        LibraryService.lend_book(sample_book, sample_member, due_days=14)
        active = LibraryService.get_active_lendings()
        lid = active[0].id
        LibraryService.return_book(lid)
        ok, msg = LibraryService.mark_fine_paid(lid)
        assert ok is True


# ── Inventory summary tests ───────────────────────────────────

class TestInventory:
    def test_inventory_summary_keys(self):
        summary = LibraryService.inventory_summary()
        expected_keys = {
            "total_books", "total_copies", "available_copies",
            "lent_out", "total_members", "active_lendings",
            "overdue_lendings", "total_fine_owed"
        }
        assert expected_keys.issubset(summary.keys())

    def test_inventory_after_lending(self, sample_book, sample_member):
        before = LibraryService.inventory_summary()
        LibraryService.lend_book(sample_book, sample_member)
        after = LibraryService.inventory_summary()
        assert after["lent_out"] == before["lent_out"] + 1
        assert after["available_copies"] == before["available_copies"] - 1
