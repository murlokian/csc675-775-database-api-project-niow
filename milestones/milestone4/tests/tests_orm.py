"""
tests_orm.py
============
Tests for the ORM layer (orm/base.py).
Each test class corresponds to one ORM method.

To add your own tests:
    1. (Optional) Create a class inheriting from the appropriate base in base.py
       - Provides reusable default field values via default_* dicts
       - tearDown() runs automatically after each test to clean up the DB
    2. Create a test class for each ORM method (e.g. TestInsert, TestQuery)
    3. Name each test method starting with test_ and include at least one assert
"""

import sys
import os
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__))))