"""
test_migrations.py
==================
Tests for orm/migrations.py.

These tests use mocking so they don't require an actual MySQL connection
for the DDL methods. The auto_create_tables test exercises the model
discovery logic with a small set of fake Base subclasses.
"""

import sys, os
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

import unittest
from unittest.mock import patch, MagicMock, call


# ---------------------------------------------------------------------------
# Patch MySQL.instance() to a fake before importing migrations so any module
# import that touches the DB doesn't try to connect.
# ---------------------------------------------------------------------------
fake_connection = MagicMock()
fake_cursor = MagicMock()


def _fake_instance():
    return fake_connection, fake_cursor


# Mock MySQL connector before importing migrations
import orm.db_connectors as dbc
dbc.MySQL.instance = staticmethod(_fake_instance)

from orm.migrations import Migrations


class TestMigrationsDDL(unittest.TestCase):
    """Test individual DDL methods - all use the fake cursor."""

    def setUp(self):
        fake_cursor.reset_mock()
        fake_connection.reset_mock()
        fake_cursor.rowcount = 1
        fake_cursor.fetchall.return_value = []

    def test_create_table_with_string_schema(self):
        Migrations.create_table("Users", "id INT PRIMARY KEY, name VARCHAR(50)")
        executed = fake_cursor.execute.call_args[0][0]
        self.assertIn("CREATE TABLE IF NOT EXISTS Users", executed)
        self.assertIn("id INT PRIMARY KEY", executed)
        fake_connection.commit.assert_called_once()

    def test_create_table_with_dict_schema(self):
        Migrations.create_table("Users", {
            "id": "INT PRIMARY KEY",
            "name": "VARCHAR(50)"
        })
        executed = fake_cursor.execute.call_args[0][0]
        self.assertIn("id INT PRIMARY KEY", executed)
        self.assertIn("name VARCHAR(50)", executed)

    def test_drop_table(self):
        Migrations.drop_table("Users")
        fake_cursor.execute.assert_called_once_with("DROP TABLE IF EXISTS Users", ())

    def test_add_column(self):
        Migrations.add_column("Users", "age", "INT")
        fake_cursor.execute.assert_called_once_with(
            "ALTER TABLE Users ADD COLUMN age INT", ()
        )

    def test_remove_column(self):
        Migrations.remove_column("Users", "age")
        fake_cursor.execute.assert_called_once_with(
            "ALTER TABLE Users DROP COLUMN age", ()
        )

    def test_rename_column_modern_syntax(self):
        Migrations.rename_column("Users", "name", "full_name")
        fake_cursor.execute.assert_called_once_with(
            "ALTER TABLE Users RENAME COLUMN name TO full_name", ()
        )

    def test_rename_column_with_type(self):
        Migrations.rename_column("Users", "name", "full_name", "VARCHAR(100)")
        fake_cursor.execute.assert_called_once_with(
            "ALTER TABLE Users CHANGE COLUMN name full_name VARCHAR(100)", ()
        )

    def test_change_column_type(self):
        Migrations.change_column_type("Users", "name", "VARCHAR(255) NOT NULL")
        fake_cursor.execute.assert_called_once_with(
            "ALTER TABLE Users MODIFY COLUMN name VARCHAR(255) NOT NULL", ()
        )

    def test_add_unique_constraint(self):
        Migrations.add_constraint("Users", "UNIQUE", "email", "uq_email")
        executed = fake_cursor.execute.call_args[0][0]
        self.assertIn("ADD CONSTRAINT uq_email UNIQUE", executed)

    def test_add_primary_key_constraint(self):
        Migrations.add_constraint("Users", "PRIMARY KEY", "user_id", "pk_users")
        executed = fake_cursor.execute.call_args[0][0]
        self.assertIn("PRIMARY KEY", executed)

    def test_unsupported_constraint_raises(self):
        with self.assertRaises(ValueError):
            Migrations.add_constraint("Users", "NOT NULL", "name", "nn_name")

    def test_remove_constraint(self):
        Migrations.remove_constraint("Users", "uq_email")
        fake_cursor.execute.assert_called_with(
            "ALTER TABLE Users DROP CONSTRAINT uq_email", ()
        )

    def test_rename_table(self):
        Migrations.rename_table("Users", "Accounts")
        fake_cursor.execute.assert_called_once_with(
            "RENAME TABLE Users TO Accounts", ()
        )

    def test_rollback_on_error(self):
        fake_cursor.execute.side_effect = Exception("boom")
        with self.assertRaises(Exception):
            Migrations.add_column("Users", "x", "INT")
        fake_connection.rollback.assert_called_once()
        fake_cursor.execute.side_effect = None  # reset


class TestAutoCreateTables(unittest.TestCase):
    """Test that auto_create_tables discovers Base subclasses correctly."""

    def setUp(self):
        fake_cursor.reset_mock()
        fake_connection.reset_mock()

    def test_discovers_base_subclasses(self):
        # _discover_models walks Base.__subclasses__() recursively
        from orm.base import Base

        # Define a temporary subclass with a __tablename__
        class FakeModel(Base):
            __tablename__ = "FakeModels"

            @classmethod
            def create(cls):
                pass

        models = Migrations._discover_models()
        self.assertIn(FakeModel, models)

        # Cleanup so subsequent tests aren't polluted
        Base.__subclasses__()  # no public way to remove, but FakeModel is GC'd when test exits


class TestApplyMigrationFile(unittest.TestCase):
    """Test the file-based migration runner."""

    def setUp(self):
        fake_cursor.reset_mock()
        fake_connection.reset_mock()
        fake_cursor.execute.side_effect = None
        # Write a small migration file
        self.path = "/tmp/_test_migration.sql"
        with open(self.path, "w") as f:
            f.write("CREATE TABLE A (id INT);\nCREATE TABLE B (id INT);\n")

    def tearDown(self):
        os.remove(self.path)

    def test_apply_runs_each_statement(self):
        result = Migrations.apply_migration(self.path)
        self.assertEqual(result, 2)
        self.assertEqual(fake_cursor.execute.call_count, 2)


if __name__ == "__main__":
    unittest.main()
