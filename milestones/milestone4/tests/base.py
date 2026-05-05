"""
tests/base.py
=============
Base test case classes inherited by all test files in tests/.
These bases are used to avoid having to make the same object
over and over when testing

Each base class provides:
    - default_* dict: reusable default field values for a model
    - tearDown():     cleans up DB records after each test

To add a new base, follow the pattern of existing classes below.
"""

import unittest
from models.models import User

class BaseUserTestCase(unittest.TestCase):

    default_user = dict(
        username="testuser",
        email="test@example.com",
        password="Password1",
        first_name="Test",
        last_name="User"
    )

    def tearDown(self):
        for user in User.all():
            User.delete(user.user_id)