"""
tests_services.py
=================
Tests for the service layer (services/auth.py).
Each test class corresponds to one service function.

To add your own tests:
    1. (Optional) Create a class inheriting from the appropriate base in base.py
        a. this is helpful for not having to make the same object each time
        b. they can also remove themselves with tearDown()
    2. Create a Class for each function you test
    3. Name your test methods for each class with 'test_' and add an assert
    4. Implement tearDown() (which runs automatically) in your base
    or in method to clean DB
"""

import sys
import os
import unittest

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__))))

from base import BaseUserTestCase, BaseLoginTestCase
from services.auth import create_user, login_user, logout_user, get_user, delete_user
from models.models import User, Login


# ---------------------------------------------------------------------------
# create_user
# ---------------------------------------------------------------------------

class TestCreateUser(BaseUserTestCase):

    def test_creates_user_successfully(self):
        user = create_user(**self.default_user)
        self.assertIsNotNone(user.user_id)
        self.assertEqual(user.username, "testuser")

    def test_password_is_hashed(self):
        user = create_user(**self.default_user)
        self.assertNotEqual(user.password, "Password1")

    def test_duplicate_username_raises_error(self):
        create_user(**self.default_user)
        with self.assertRaises(RuntimeError):
            create_user(**{**self.default_user, "email": "different@example.com"})

    def test_invalid_email_raises_error(self):
        with self.assertRaises(ValueError):
            create_user(**{**self.default_user, "email": "not-an-email"})


# ---------------------------------------------------------------------------
# login_user
# ---------------------------------------------------------------------------

# @unittest.skip("Not ready yet")
class TestLoginUser(BaseUserTestCase):

    def setUp(self):
        self.user = create_user(**self.default_user)

    def test_login_returns_login_instance(self):
        login = login_user(username="testuser", password="Password1")
        self.assertIsNotNone(login.login_id)

    def test_login_is_active(self):
        login = login_user(username="testuser", password="Password1")
        self.assertTrue(login.is_active)

    def test_login_associates_correct_user(self):
        login = login_user(username="testuser", password="Password1")
        self.assertEqual(login.user_id, self.user.user_id)

    def test_wrong_password_raises_error(self):
        with self.assertRaises(RuntimeError):
            login_user(username="testuser", password="WrongPass1")

    def test_nonexistent_user_raises_error(self):
        with self.assertRaises(RuntimeError):
            login_user(username="ghost", password="Password1")

    def test_empty_username_raises_error(self):
        with self.assertRaises(ValueError):
            login_user(username="", password="Password1")

    def test_empty_password_raises_error(self):
        with self.assertRaises(ValueError):
            login_user(username="testuser", password="")

    def test_second_login_deactivates_first(self):
        first = login_user(username="testuser", password="Password1")
        login_user(username="testuser", password="Password1")

        # re-fetch the first session from DB to check its current state
        updated = Login.query(login_id=first.login_id)
        self.assertFalse(updated[0].is_active)


# ---------------------------------------------------------------------------
# logout_user
# ---------------------------------------------------------------------------

# @unittest.skip("Not ready yet")
class TestLogoutUser(BaseLoginTestCase):

    def test_logout_returns_true(self):
        result = logout_user(self.login.login_id)
        self.assertTrue(result)

    def test_logout_deactivates_session(self):
        logout_user(self.login.login_id)
        updated = Login.query(login_id=self.login.login_id)
        self.assertFalse(updated[0].is_active)

    def test_logout_nonexistent_session_raises_error(self):
        with self.assertRaises(RuntimeError):
            logout_user(login_id=999999)

    def test_logout_already_inactive_raises_error(self):
        logout_user(self.login.login_id)
        with self.assertRaises(RuntimeError):
            logout_user(self.login.login_id)

    def test_logout_missing_login_id_raises_error(self):
        with self.assertRaises(ValueError):
            logout_user(login_id=None)


# ---------------------------------------------------------------------------
# get_user
# ---------------------------------------------------------------------------

# @unittest.skip("Not ready yet")
class TestGetUser(BaseLoginTestCase):

    def test_get_user_returns_correct_user(self):
        fetched = get_user(self.user.user_id)
        self.assertEqual(fetched.user_id, self.user.user_id)
        self.assertEqual(fetched.username, self.user.username)

    def test_get_user_nonexistent_raises_error(self):
        with self.assertRaises(RuntimeError):
            get_user(user_id=999999)

    def test_get_user_missing_id_raises_error(self):
        with self.assertRaises(ValueError):
            get_user(user_id=None)


# ---------------------------------------------------------------------------
# delete_user
# ---------------------------------------------------------------------------

# @unittest.skip("Not ready yet")
class TestDeleteUser(BaseLoginTestCase):

    def test_delete_user_returns_true(self):
        result = delete_user(self.login.login_id, self.user.user_id)
        self.assertTrue(result)

    def test_delete_user_removes_from_db(self):
        delete_user(self.login.login_id, self.user.user_id)
        with self.assertRaises(RuntimeError):
            get_user(self.user.user_id)

    def test_delete_nonexistent_user_raises_error(self):
        with self.assertRaises(PermissionError):
            delete_user(self.login.login_id, user_id=999999)

    def test_delete_user_missing_id_raises_error(self):
        with self.assertRaises(ValueError):
            delete_user(self.login.login_id, user_id=None)

    def tearDown(self):
        # user may already be deleted in some tests, so we catch and ignore that case
        for user in User.all():
            try:
                User.delete(user.user_id)
            except Exception:
                pass