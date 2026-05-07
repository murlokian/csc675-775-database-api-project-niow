"""
tests_connection.py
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

import mysql.connector

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

import unittest
from orm.db_connectors import MySQL

# Tests connection to local MySQL server
class TestDatabaseConnection(unittest.TestCase):

    def test_connection(self):
        connection, cursor = MySQL.instance()
        self.assertIsNotNone(connection, "Could not connect to db. Check your .env file")
        self.assertIsNotNone(cursor)
        cursor.close()
        connection.close()

    def test_database_has_correct_schema(self):
        connection, cursor = MySQL.instance()

        cursor.execute("SELECT DATABASE();")
        db = cursor.fetchone()
        self.assertIsNotNone(db, "No database selected")

        cursor.execute("SHOW TABLES;")
        tables = cursor.fetchall()
        expected_number_of_tables = 45
        self.assertEqual(len(tables), expected_number_of_tables, f"Expected {expected_number_of_tables} tables,"
                                f" found {len(tables)}. Don't forget to run the .sql files to build the database")

        cursor.close()
        connection.close()
