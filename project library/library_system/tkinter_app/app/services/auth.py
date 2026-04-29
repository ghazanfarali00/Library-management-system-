"""
auth.py - Authentication service.
Business logic for login / session management.
"""

from typing import Optional
from app.models.user import Admin, AdminModel
from app.utils.validators import validate_username, validate_password


class AuthService:
    """Handles admin authentication and session state."""

    _current_admin: Optional[Admin] = None

    @classmethod
    def login(cls, username: str, password: str) -> tuple:
        """
        Attempt login.
        Returns (success: bool, message: str).
        """
        ok, msg = validate_username(username)
        if not ok:
            return False, msg

        admin = AdminModel.find_by_username(username.strip())
        if admin is None:
            return False, "Username not found."
        if admin.password != password:
            return False, "Incorrect password."

        cls._current_admin = admin
        return True, f"Welcome, {admin.username}!"

    @classmethod
    def logout(cls) -> None:
        cls._current_admin = None

    @classmethod
    def is_authenticated(cls) -> bool:
        return cls._current_admin is not None

    @classmethod
    def current_user(cls) -> Optional[Admin]:
        return cls._current_admin

    @classmethod
    def change_password(cls, username: str,
                        old_password: str, new_password: str) -> tuple:
        """Change password after verifying the old one."""
        ok, msg = cls.login(username, old_password)
        if not ok:
            return False, "Old password is incorrect."
        ok2, msg2 = validate_password(new_password)
        if not ok2:
            return False, msg2
        AdminModel.update_password(username, new_password)
        return True, "Password changed successfully."
