"""
validators.py - Input validation helpers.
All functions return (is_valid: bool, error_message: str).
"""

import re
from typing import Tuple


def validate_non_empty(value: str, field_name: str) -> Tuple[bool, str]:
    if not value or not value.strip():
        return False, f"{field_name} cannot be empty."
    return True, ""


def validate_isbn(isbn: str) -> Tuple[bool, str]:
    """Validate ISBN-10 or ISBN-13 (digits only, hyphens ignored)."""
    clean = isbn.replace("-", "").replace(" ", "")
    if len(clean) not in (10, 13):
        return False, "ISBN must be 10 or 13 digits."
    if not clean.isdigit():
        return False, "ISBN must contain only digits (hyphens allowed)."
    return True, ""


def validate_email(email: str) -> Tuple[bool, str]:
    pattern = r"^[\w\.-]+@[\w\.-]+\.\w{2,}$"
    if not re.match(pattern, email.strip()):
        return False, "Enter a valid email address."
    return True, ""


def validate_phone(phone: str) -> Tuple[bool, str]:
    """Allow empty or 7-15 digit phone numbers (with optional + and spaces)."""
    if not phone.strip():
        return True, ""
    clean = re.sub(r"[\s\-\(\)]", "", phone)
    if clean.startswith("+"):
        clean = clean[1:]
    if not clean.isdigit() or not (7 <= len(clean) <= 15):
        return False, "Phone number must be 7-15 digits."
    return True, ""


def validate_positive_int(value: str, field_name: str) -> Tuple[bool, str]:
    try:
        n = int(value)
        if n <= 0:
            raise ValueError
        return True, ""
    except (ValueError, TypeError):
        return False, f"{field_name} must be a positive integer."


def validate_username(username: str) -> Tuple[bool, str]:
    if len(username.strip()) < 3:
        return False, "Username must be at least 3 characters."
    if not re.match(r"^\w+$", username.strip()):
        return False, "Username may only contain letters, digits, and underscores."
    return True, ""


def validate_password(password: str) -> Tuple[bool, str]:
    if len(password) < 6:
        return False, "Password must be at least 6 characters."
    return True, ""
