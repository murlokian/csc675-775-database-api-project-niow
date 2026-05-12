# EXTRA CREDIT AND OPTIONAL (3 points)
# migrations.py
#
# This file is responsible for managing database migrations. Migrations allow you to manage changes
# to the database schema over time, including creating tables, adding columns, and modifying the schema.
#
# Students are required to implement the following methods to perform migration tasks on the database.
#
# Example migration tasks include:
#   - Creating a new table.
#   - Adding new columns to an existing table.
#   - Removing columns from an existing table.
#   - Renaming columns in a table.
#   - Altering column types or constraints.
#
# Each method should:
#   - Open a connection and cursor to the database.
#   - Ensure the connection and cursor are properly closed after the operation, even in case of errors.
#   - Handle exceptions with appropriate error messages.
#   - Commit the transaction if the operation is successful, and rollback if there is an error.
from orm.db_connectors import MySQL
from orm.base import Base

class Migrations:

    @classmethod
    def _execute(cls, sql, params=None, fetch=False):
        connection, cursor = MySQL.instance()
        try:
            cursor.execute(sql, params or ())
            if fetch:
                result = cursor.fetchall()
            else:
                result = cursor.rowcount
            connection.commit()
            return result
        except Exception:
            connection.rollback()
            raise
        finally:
            cursor.close()
            connection.close()

    @classmethod
    def _discover_models(cls):
        """Return every concrete subclass of Base that has a __tablename__."""
        seen = set()
        stack = list(Base.__subclasses__())
        while stack:
            klass = stack.pop()
            if klass in seen:
                continue
            seen.add(klass)
            stack.extend(klass.__subclasses__())
        return [k for k in seen if getattr(k, "__tablename__", None)]
    @classmethod
    def create_table(cls, table_name, schema):
        if isinstance(schema, dict):
            schema = ", ".join(f"{name} {definition}" for name, definition in schema.items())

        sql = f"CREATE TABLE IF NOT EXISTS {table_name} ({schema})"
        return cls._execute(sql)

    @classmethod
    def drop_table(cls, table_name):
        """Drop a table if it exists."""
        return cls._execute(f"DROP TABLE IF EXISTS {table_name}")

    @classmethod
    def add_column(cls, table_name, column_name, column_type):
        """Add a new column to an existing table.
        """
        return cls._execute(
            f"ALTER TABLE {table_name} ADD COLUMN {column_name} {column_type}"
        )

    @classmethod
    def remove_column(cls, table_name, column_name):
        """Remove a column from an existing table.

        """
        return cls._execute(
            f"ALTER TABLE {table_name} DROP COLUMN {column_name}"
        )

    @classmethod
    def rename_column(cls, table_name, old_column_name, new_column_name, column_type=None):
        """Rename a column in an existing table.
        """
        if column_type:
            sql = (
                f"ALTER TABLE {table_name} "
                f"CHANGE COLUMN {old_column_name} {new_column_name} {column_type}"
            )
        else:
            sql = (
                f"ALTER TABLE {table_name} "
                f"RENAME COLUMN {old_column_name} TO {new_column_name}"
            )
        return cls._execute(sql)

    @classmethod
    def change_column_type(cls, table_name, column_name, new_column_type):
        """Change the data type of an existing column.
        """
        return cls._execute(
            f"ALTER TABLE {table_name} MODIFY COLUMN {column_name} {new_column_type}"
        )

    @classmethod
    def add_constraint(cls, table_name, constraint_type, column_name, constraint_name):
        """Add a constraint to a column (e.g., UNIQUE, NOT NULL).
        """
        ctype = constraint_type.upper().strip()
        if ctype == "UNIQUE":
            sql = (
                f"ALTER TABLE {table_name} "
                f"ADD CONSTRAINT {constraint_name} UNIQUE ({column_name})"
            )
        elif ctype == "PRIMARY KEY":
            sql = (
                f"ALTER TABLE {table_name} "
                f"ADD CONSTRAINT {constraint_name} PRIMARY KEY ({column_name})"
            )
        else:
            raise ValueError(
                f"Unsupported constraint type {constraint_type!r}. "
                f"Use 'UNIQUE' or 'PRIMARY KEY'. For NOT NULL, "
                f"redefine the column with change_column_type()."
            )
        return cls._execute(sql)

    @classmethod
    def remove_constraint(cls, table_name, constraint_name):
        """Remove a constraint from a column.
        """
        try:
            return cls._execute(
                f"ALTER TABLE {table_name} DROP CONSTRAINT {constraint_name}"
            )
        except Exception:
            # Older MySQL or unique constraints are stored as indexes
            return cls._execute(
                f"ALTER TABLE {table_name} DROP INDEX {constraint_name}"
            )

    @classmethod
    def rename_table(cls, old_table_name, new_table_name):
        """Rename an existing table.

        """
        return cls._execute(
            f"RENAME TABLE {old_table_name} TO {new_table_name}"
        )

    @classmethod
    def apply_migration(cls, migration_file):
        """Apply a migration from a given migration file.
        """
        with open(migration_file, "r", encoding="utf-8") as f:
            sql_text = f.read()

        statements = [s.strip() for s in sql_text.split(";") if s.strip()]

        connection, cursor = MySQL.instance()
        try:
            for statement in statements:
                cursor.execute(statement)
            connection.commit()
            return len(statements)
        except Exception:
            connection.rollback()
            raise
        finally:
            cursor.close()
            connection.close()

    @classmethod
    def rollback_migration(cls, migration_file):
        """Rollback a previously applied migration.
        """
        if migration_file.endswith(".sql"):
            rollback_file = migration_file[:-4] + ".down.sql"
        else:
            rollback_file = migration_file + ".down.sql"

        return cls.apply_migration(rollback_file)

