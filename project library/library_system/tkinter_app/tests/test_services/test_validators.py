"""
test_validators.py - Unit tests for input validation helpers.
"""

import pytest
from app.utils.validators import (
    validate_non_empty, validate_isbn, validate_email,
    validate_phone, validate_positive_int,
    validate_username, validate_password,
)


class TestValidateNonEmpty:
    def test_valid_string(self):
        ok, _ = validate_non_empty("Hello", "Field")
        assert ok is True

    def test_empty_string(self):
        ok, msg = validate_non_empty("", "Name")
        assert ok is False
        assert "Name" in msg

    def test_whitespace_only(self):
        ok, _ = validate_non_empty("   ", "Field")
        assert ok is False


class TestValidateISBN:
    def test_valid_isbn13(self):
        ok, _ = validate_isbn("9780132350884")
        assert ok is True

    def test_valid_isbn10(self):
        ok, _ = validate_isbn("0132350882")
        assert ok is True

    def test_isbn_with_hyphens(self):
        ok, _ = validate_isbn("978-0-13-235088-4")
        assert ok is True

    def test_isbn_wrong_length(self):
        ok, _ = validate_isbn("12345")
        assert ok is False

    def test_isbn_non_digits(self):
        ok, _ = validate_isbn("97801323508xx")
        assert ok is False


class TestValidateEmail:
    def test_valid_email(self):
        ok, _ = validate_email("user@example.com")
        assert ok is True

    def test_missing_at(self):
        ok, _ = validate_email("userexample.com")
        assert ok is False

    def test_missing_domain(self):
        ok, _ = validate_email("user@")
        assert ok is False

    def test_short_tld(self):
        ok, _ = validate_email("user@example.c")
        assert ok is False


class TestValidatePhone:
    def test_empty_phone_is_valid(self):
        ok, _ = validate_phone("")
        assert ok is True

    def test_valid_local_phone(self):
        ok, _ = validate_phone("03001234567")
        assert ok is True

    def test_valid_international(self):
        ok, _ = validate_phone("+923001234567")
        assert ok is True

    def test_too_short(self):
        ok, _ = validate_phone("123")
        assert ok is False

    def test_letters_in_phone(self):
        ok, _ = validate_phone("0300abc1234")
        assert ok is False


class TestValidatePositiveInt:
    def test_valid_positive(self):
        ok, _ = validate_positive_int("5", "Copies")
        assert ok is True

    def test_zero_fails(self):
        ok, _ = validate_positive_int("0", "Copies")
        assert ok is False

    def test_negative_fails(self):
        ok, _ = validate_positive_int("-3", "Copies")
        assert ok is False

    def test_non_integer(self):
        ok, _ = validate_positive_int("abc", "Copies")
        assert ok is False


class TestValidateUsername:
    def test_valid_username(self):
        ok, _ = validate_username("admin_1")
        assert ok is True

    def test_too_short(self):
        ok, _ = validate_username("ab")
        assert ok is False

    def test_special_chars(self):
        ok, _ = validate_username("user@name")
        assert ok is False


class TestValidatePassword:
    def test_valid_password(self):
        ok, _ = validate_password("securepass")
        assert ok is True

    def test_too_short(self):
        ok, msg = validate_password("abc")
        assert ok is False
        assert "6" in msg
