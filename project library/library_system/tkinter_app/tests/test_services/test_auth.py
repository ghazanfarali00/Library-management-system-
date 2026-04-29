"""
test_auth.py - Unit tests for AuthService.
"""

import pytest
from app.services.auth import AuthService


class TestAuthServiceLogin:
    def test_login_with_default_credentials(self):
        ok, msg = AuthService.login("admin", "admin123")
        assert ok is True
        assert "Welcome" in msg

    def test_login_wrong_password(self):
        ok, msg = AuthService.login("admin", "wrongpass")
        assert ok is False
        assert "Incorrect" in msg

    def test_login_unknown_username(self):
        ok, msg = AuthService.login("ghost", "pass")
        assert ok is False
        assert "not found" in msg.lower()

    def test_login_sets_current_user(self):
        AuthService.login("admin", "admin123")
        assert AuthService.is_authenticated() is True
        assert AuthService.current_user().username == "admin"

    def test_logout_clears_session(self):
        AuthService.login("admin", "admin123")
        AuthService.logout()
        assert AuthService.is_authenticated() is False
        assert AuthService.current_user() is None

    def test_login_with_empty_username_fails(self):
        ok, _ = AuthService.login("", "admin123")
        assert ok is False

    def test_login_username_too_short_fails(self):
        ok, _ = AuthService.login("ab", "admin123")
        assert ok is False


class TestAuthServiceChangePassword:
    def test_change_password_success(self):
        ok, msg = AuthService.change_password("admin", "admin123", "newpass99")
        assert ok is True
        # Can now login with new password
        ok2, _ = AuthService.login("admin", "newpass99")
        assert ok2 is True

    def test_change_password_wrong_old_fails(self):
        ok, _ = AuthService.change_password("admin", "badold", "newpass")
        assert ok is False

    def test_change_password_too_short_fails(self):
        ok, msg = AuthService.change_password("admin", "admin123", "abc")
        assert ok is False
        assert "6" in msg
