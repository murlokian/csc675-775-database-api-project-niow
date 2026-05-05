"""
tests_models.py
===============
Tests for the model layer (models/models.py).
Each test class corresponds to one model.

To add your own tests:
    1. (Optional) Create a class inheriting from the appropriate base in base.py
       - Provides reusable default field values via default_* dicts
       - tearDown() runs automatically after each test to clean up the DB
    2. Create a test class for each model (e.g. TestUser, TestTrack)
    3. Name each test method starting with test_ and include at least one assert
"""

import sys
import os
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__))))

import unittest
from models.models import User

# NOTES
# gets the record with id recipe_id = __ from the table Recipe in the database
# recipe1 = Recipe.get(Recipe)

class TestUser(unittest.TestCase):

    # Tests to make sure table_descriptor matches our database table name
    def test_table_descriptor(self):
        self.assertEqual(User.table_descriptor(), "Users")
