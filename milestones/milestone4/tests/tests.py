"""
tests.py
========
This just has a db connection test that checks your db is loaded with schema

DON'T FORGET TO RUN schema.sql AND inserts.sql TO INTERACT PROPERLY WITH DB
"""

# This file is to perform tests to models such as getting a record, inserting, updating ...
#
# You must test your models and services using your own test scripts based on your ORM implementations
#
# Your tests should demonstrate:
#     table creation from models,
#     inserting and updating records,
#     querying data via ORM methods,
#     relationship loading and backreferences,
#     and service-layer usage.
#
# Tests do not need to be formal unit tests, but they must be clear, meaningful, and free of errors.

import sys
import os
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

import unittest
from orm.db_connectors import MySQL

# Tests connection to local MySQL server
class TestDatabaseConnection(unittest.TestCase):

    def test_connection(self):
        connection, cursor = MySQL.instance()

        cursor.execute("SELECT DATABASE();")
        db = cursor.fetchone()
        self.assertIsNotNone(db, "No database selected")

        cursor.execute("SHOW TABLES;")
        tables = cursor.fetchall()
        self.assertEqual(len(tables), 43, f"Expected 43 tables, found {len(tables)}")

        cursor.close()
        connection.close()