"""
tests_services.py
=================
Tests for the service layer (services/services.py).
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
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__))))

from base import BaseUserTestCase
from services.services import create_user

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