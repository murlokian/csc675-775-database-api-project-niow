"""
test_connection.py
========
This just has a db connection test that checks your db is loaded with schema

DON'T FORGET TO RUN schema.sql AND business-rules.sql in DataGrip TO INTERACT PROPERLY WITH DB
"""

import sys
import os

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

import unittest
from orm.db_connectors import MySQL

# Tests connection to local MySQL server
class TestDatabaseConnection(unittest.TestCase):

    def test_connection(self):
        try:
            connection, cursor = MySQL.instance()
        except RuntimeError as e:
            self.fail(
                f"\n\nDatabase connection failed. Check your .env file.\n"
                f"Make sure the following are set correctly:\n"
                f"  DB_HOST, DB_USER, DB_PASSWORD, DB_NAME\n"
                f"Error: {e}"
            )

        self.assertIsNotNone(connection, "Connection is None despite no error")
        self.assertIsNotNone(cursor, "Cursor is None despite no error")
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
