"""
tests.py
========
This is the runner for all tests using the unittest package.
It defines base connection tests and runs the other tests files in `tests/`
DONT FORGET TO RUN schema.sql AND inserts.sql TO INTERACT PROPERLY WITH DB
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

# gets the record with id recipe_id = __ from the table Recipe in the database
# recipe1 = Recipe.get(Recipe)

import sys
import os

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

if __name__ == "__main__":
    loader = unittest.TestLoader()
    suite = unittest.TestSuite()
    suite.addTests(loader.loadTestsFromTestCase(TestDatabaseConnection))

    for module in ["tests.tests_orm", "tests.tests_models", "tests.tests_services"]:
        suite.addTests(loader.loadTestsFromName(module))

    unittest.TextTestRunner(verbosity=2).run(suite)