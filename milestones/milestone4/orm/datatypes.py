# datatypes.py
#
# This file defines the data types used in the ORM framework. Each class represents
# a specific column type that can be used in the database schema. These types
# are then used by the ORM's base class to define columns in database tables.
#
# The `Column` class in the ORM will reference these data types to configure the
# column's behavior, such as validating values, determining the SQL representation,
# and enforcing constraints.
#
# For example,
#   - The `Integer` class represents an INTEGER column type in SQL.
#   - The `String` class represents a TEXT column type with an optional length constraint.
#   - The `Boolean` class represents a BOOLEAN column type.
#
# Students should implement the missing methods for each type (e.g., `get_sql`, `validate`)
# to ensure proper integration with the ORM and the generation of valid SQL queries.
#
# Example usage in the ORM base class:
#
#   class User:
#       id = Column(Integer, primary_key=True)   # An INTEGER primary key column
#       name = Column(String(255), nullable=False)  # A TEXT column with a length of 255, not nullable
#       is_active = Column(Boolean, default=True)  # A BOOLEAN column with a default value of True
#       created_at = Column(Date)  # A DATE column
#
#   This would represent a "User" table with columns: "id", "name", "is_active", and "created_at".
#   The ORM will use the data types (Integer, String, Boolean, Date) to validate values and generate
#   SQL queries when interacting with the database.

class Integer:
    _RANGES = {
        "TINYINT": (-128, 127),
        "SMALLINT": (-32768, 32767),
        "MEDIUMINT": (-8388608, 8388607),
        "INT": (-2147483648, 2147483647),
        "INTEGER": (-2147483648, 2147483647),
        "BIGINT": (-9223372036854775808, 9223372036854775807),
    }

    def __init__(self, type="INTEGER", length=None):
        self.type = type.upper()
        self.length = length

    # TODO: Implement a method to validate if the integer type is within valid ranges (e.g., for different database systems)
    def validate(self):
        if self.type not in self._RANGES:
            raise ValueError(
                f"Invalid integer type {self.type!r}. "
                f"Expected one of {sorted(self._RANGES)}."
            )
        if self.length is not None:
            if not isinstance(self.length, int) or self.length <= 0:
                raise ValueError(
                    f"Integer display length must be a positive int, got {self.length!r}."
                )

        if value is not None:
            # bool is technically an int subclass in Python, reject it explicitly
            if not isinstance(value, int) or isinstance(value, bool):
                raise TypeError(
                    f"Expected int for {self.type}, got {type(value).__name__}."
                )
            low, high = self._RANGES[self.type]
            if not (low <= value <= high):
                raise ValueError(
                    f"Value {value} out of range for {self.type} ({low}..{high})."
                )
        return True

    # TODO: Implement a method to get the SQL representation of the integer type (e.g., "INTEGER", "TINYINT", ...)
    def to_sql(self):
        self.validate()
        if self.length is not None:
            return f"{self.type}({self.length})"
        return self.type


class String:
    # MySQL hard limits on these types' length parameter.
    _MAX_LENGTHS = {
        "CHAR": 255,
        "VARCHAR": 65535,
    }

    def __init__(self, type='TEXT', length=None):
        self.type = type.upper()
        self.length = length

    # TODO: Implement a method to validate if the length is a positive integer and within valid database constraints
    def validate_length(self):
        if self.type in ("CHAR", "VARCHAR"):
            if self.length is None:
                raise ValueError(f"{self.type} requires an explicit length.")
            if not isinstance(self.length, int) or self.length <= 0:
                raise ValueError(
                    f"{self.type} length must be a positive int, got {self.length!r}."
                )
            limit = self._MAX_LENGTHS[self.type]
            if self.length > limit:
                raise ValueError(
                    f"{self.type} length {self.length} exceeds maximum {limit}."
                )
        elif self.length is not None:
            # TEXT does not take a length, but reject obviously bad ones anyway.
            if not isinstance(self.length, int) or self.length <= 0:
                raise ValueError(
                    f"Length must be a positive int, got {self.length!r}."
                )
        return True

    def validate(self, value=None):
        if self.type not in ("TEXT", "VARCHAR", "CHAR"):
            raise ValueError(
                f"Invalid string type {self.type!r}. Expected TEXT, VARCHAR or CHAR."
            )
        self.validate_length()

        if value is not None:
            if not isinstance(value, str):
                raise TypeError(
                    f"Expected str for {self.type}, got {type(value).__name__}."
                )
            if self.length is not None and len(value) > self.length:
                raise ValueError(
                    f"String of length {len(value)} exceeds {self.type}({self.length})."
                )
        return True

    # TODO: Implement a method to get the SQL representation of the string type, including length if provided (e.g., "TEXT(255), VARCHAR(255), CHAR(2) ...")
    def to_sql(self):
        self.validate_length()
        if self.type in ("CHAR", "VARCHAR"):
            return f"{self.type}({self.length})"
        # TEXT does not take a length parameter in MySQL
        return self.type

class Float:
    _VALID = {"FLOAT", "DOUBLE", "REAL"}
    def __init__(self, type='FLOAT'):
        self.type = type.upper()

    # TODO: Implement a method to validate if the float type fits the allowed precision for the database (e.g., not exceeding maximum limits)
    def validate(self):
        if self.type not in self._VALID:
            raise ValueError(
                f"Invalid float type {self.type!r}. Expected one of {sorted(self._VALID)}."
            )
        if value is not None:
            if isinstance(value, bool) or not isinstance(value, (int, float)):
                raise TypeError(
                    f"Expected float/int for {self.type}, got {type(value).__name__}."
                )
        return True

    # TODO: Implement a method to get the SQL representation of the float type (e.g., "REAL")
    def to_sql(self):
        self.validate()
        return self.type

class Boolean:
    def __init__(self):
        self.type = "BOOLEAN"

    # TODO: Implement a method to validate if the boolean type is correctly represented (should only allow True, False, or NULL)
    def validate(self):
        if value is None:
            return True
        if isinstance(value, bool):
            return True
            # MySQL accepts 0/1 for BOOLEAN; allow it but reject anything else.
        if isinstance(value, int) and value in (0, 1):
            return True
        raise TypeError(
            f"Expected bool (or 0/1) for BOOLEAN, got {type(value).__name__}: {value!r}."
        )

    # TODO: Implement a method to get the SQL representation of the boolean type (e.g., "BOOLEAN")
    def to_sql(self):
        return self.type


class Date:
    _VALID = {"DATE", "DATETIME", "TIMESTAMP", "TIME", "YEAR"}
    _FORMATS = {
        "DATE": "%Y-%m-%d",
        "DATETIME": "%Y-%m-%d %H:%M:%S",
        "TIMESTAMP": "%Y-%m-%d %H:%M:%S",
        "TIME": "%H:%M:%S",
    }

    def __init__(self, type='DATE'):
        self.type = type.upper()

    # TODO: Implement a method to validate if the date type is correctly formatted (e.g., for DATE: "YYYY-MM-DD")
    def validate(self):
        if self.type not in self._VALID:
            raise ValueError(
                f"Invalid date type {self.type!r}. Expected one of {sorted(self._VALID)}."
            )
        if value is None:
            return True

            # datetime / date / time objects are always fine.
        import datetime as _dt
        if isinstance(value, (_dt.date, _dt.datetime, _dt.time)):
            return True

        # If the user passed a string, do a soft format check.
        if isinstance(value, str):
            try:
                if self.type == "YEAR":
                    year = int(value)
                    if not (1901 <= year <= 2155):
                        raise ValueError("YEAR must be between 1901 and 2155.")
                else:
                    _dt.datetime.strptime(value, self._FORMATS[self.type])
                return True
            except ValueError as exc:
                raise ValueError(
                    f"Invalid {self.type} value {value!r}: {exc}"
                )

        raise TypeError(
            f"Expected datetime/date/time or string for {self.type}, "
            f"got {type(value).__name__}."
        )

    # TODO: Implement a method to get the SQL representation of the date type (e.g., "DATE", "TIMESTAMP", "DATETIME"...)
    def to_sql(self):
        self.validate()
        return self.type

class Decimal:

    def __init__(self, precision=10, scale=2):
        self.type = "DECIMAL"
        self.precision = precision
        self.scale = scale

    def validate(self, value=None):
        if not isinstance(self.precision, int) or self.precision <= 0:
            raise ValueError(
                f"DECIMAL precision must be a positive int, got {self.precision!r}."
            )
        if not isinstance(self.scale, int) or self.scale < 0:
            raise ValueError(
                f"DECIMAL scale must be a non-negative int, got {self.scale!r}."
            )
        if self.scale > self.precision:
            raise ValueError(
                f"DECIMAL scale ({self.scale}) cannot exceed precision ({self.precision})."
            )

        if value is not None:
            from decimal import Decimal as _Dec, InvalidOperation
            try:
                _Dec(str(value))
            except (InvalidOperation, ValueError):
                raise TypeError(
                    f"Value {value!r} is not a valid decimal."
                )
        return True

    def to_sql(self):
        self.validate()
        return f"{self.type}({self.precision}, {self.scale})"
