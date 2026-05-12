"""
test_datatypes.py
=================
Unit tests for orm/datatypes.py.

Tests cover:
    - to_sql() output for every type
    - validate() rejects bad type configurations
    - validate(value) accepts valid values
    - validate(value) rejects invalid values
    - boundary conditions (range limits, length limits, scale > precision, etc.)
"""

import sys, os
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

import unittest
from datetime import date, datetime, time
from orm.datatypes import Integer, String, Float, Boolean, Date, Decimal


# ---------------------------------------------------------------------------
# Integer
# ---------------------------------------------------------------------------
class TestInteger(unittest.TestCase):

    def test_default_to_sql(self):
        self.assertEqual(Integer().to_sql(), "INTEGER")

    def test_named_types_to_sql(self):
        self.assertEqual(Integer(type="TINYINT").to_sql(), "TINYINT")
        self.assertEqual(Integer(type="BIGINT").to_sql(), "BIGINT")
        self.assertEqual(Integer(type="SMALLINT").to_sql(), "SMALLINT")

    def test_to_sql_with_length(self):
        self.assertEqual(Integer(type="INT", length=11).to_sql(), "INT(11)")

    def test_invalid_type_raises(self):
        with self.assertRaises(ValueError):
            Integer(type="FAKEINT").to_sql()

    def test_invalid_length_raises(self):
        with self.assertRaises(ValueError):
            Integer(length=-5).to_sql()
        with self.assertRaises(ValueError):
            Integer(length="five").to_sql()

    def test_validate_in_range(self):
        self.assertTrue(Integer(type="TINYINT").validate(127))
        self.assertTrue(Integer(type="TINYINT").validate(-128))

    def test_validate_out_of_range(self):
        with self.assertRaises(ValueError):
            Integer(type="TINYINT").validate(128)
        with self.assertRaises(ValueError):
            Integer(type="TINYINT").validate(-129)

    def test_validate_rejects_non_int(self):
        with self.assertRaises(TypeError):
            Integer().validate("42")
        with self.assertRaises(TypeError):
            Integer().validate(3.14)

    def test_validate_rejects_bool(self):
        # bool is technically int in Python, but we want to reject it
        with self.assertRaises(TypeError):
            Integer().validate(True)

    def test_validate_none(self):
        self.assertTrue(Integer().validate(None))


# ---------------------------------------------------------------------------
# String
# ---------------------------------------------------------------------------
class TestString(unittest.TestCase):

    def test_default_text_to_sql(self):
        self.assertEqual(String().to_sql(), "TEXT")

    def test_varchar_to_sql(self):
        self.assertEqual(String(type="VARCHAR", length=50).to_sql(), "VARCHAR(50)")

    def test_char_to_sql(self):
        self.assertEqual(String(type="CHAR", length=2).to_sql(), "CHAR(2)")

    def test_varchar_without_length_raises(self):
        with self.assertRaises(ValueError):
            String(type="VARCHAR").to_sql()

    def test_char_without_length_raises(self):
        with self.assertRaises(ValueError):
            String(type="CHAR").to_sql()

    def test_varchar_oversize_raises(self):
        with self.assertRaises(ValueError):
            String(type="VARCHAR", length=999999).to_sql()

    def test_char_oversize_raises(self):
        with self.assertRaises(ValueError):
            String(type="CHAR", length=300).to_sql()

    def test_invalid_type_raises(self):
        with self.assertRaises(ValueError):
            String(type="JSON").validate()

    def test_validate_value_too_long(self):
        with self.assertRaises(ValueError):
            String(type="VARCHAR", length=5).validate("toolong!")

    def test_validate_value_ok(self):
        self.assertTrue(String(type="VARCHAR", length=5).validate("ok"))

    def test_validate_rejects_non_string(self):
        with self.assertRaises(TypeError):
            String().validate(123)


# ---------------------------------------------------------------------------
# Float
# ---------------------------------------------------------------------------
class TestFloat(unittest.TestCase):

    def test_default_to_sql(self):
        self.assertEqual(Float().to_sql(), "FLOAT")

    def test_double_to_sql(self):
        self.assertEqual(Float(type="DOUBLE").to_sql(), "DOUBLE")

    def test_real_to_sql(self):
        self.assertEqual(Float(type="REAL").to_sql(), "REAL")

    def test_invalid_type_raises(self):
        with self.assertRaises(ValueError):
            Float(type="NUMBER").to_sql()

    def test_validate_accepts_int_and_float(self):
        self.assertTrue(Float().validate(1))
        self.assertTrue(Float().validate(1.5))

    def test_validate_rejects_bool(self):
        with self.assertRaises(TypeError):
            Float().validate(True)

    def test_validate_rejects_string(self):
        with self.assertRaises(TypeError):
            Float().validate("1.5")


# ---------------------------------------------------------------------------
# Boolean
# ---------------------------------------------------------------------------
class TestBoolean(unittest.TestCase):

    def test_to_sql(self):
        self.assertEqual(Boolean().to_sql(), "BOOLEAN")

    def test_validate_true_false(self):
        self.assertTrue(Boolean().validate(True))
        self.assertTrue(Boolean().validate(False))

    def test_validate_zero_one(self):
        self.assertTrue(Boolean().validate(0))
        self.assertTrue(Boolean().validate(1))

    def test_validate_none(self):
        self.assertTrue(Boolean().validate(None))

    def test_validate_rejects_other_int(self):
        with self.assertRaises(TypeError):
            Boolean().validate(2)

    def test_validate_rejects_string(self):
        with self.assertRaises(TypeError):
            Boolean().validate("true")


# ---------------------------------------------------------------------------
# Date
# ---------------------------------------------------------------------------
class TestDate(unittest.TestCase):

    def test_date_to_sql(self):
        self.assertEqual(Date().to_sql(), "DATE")

    def test_datetime_to_sql(self):
        self.assertEqual(Date(type="DATETIME").to_sql(), "DATETIME")

    def test_timestamp_to_sql(self):
        self.assertEqual(Date(type="TIMESTAMP").to_sql(), "TIMESTAMP")

    def test_time_to_sql(self):
        self.assertEqual(Date(type="TIME").to_sql(), "TIME")

    def test_year_to_sql(self):
        self.assertEqual(Date(type="YEAR").to_sql(), "YEAR")

    def test_invalid_type_raises(self):
        with self.assertRaises(ValueError):
            Date(type="MONTH").to_sql()

    def test_accepts_datetime_object(self):
        self.assertTrue(Date(type="DATETIME").validate(datetime.now()))

    def test_accepts_date_object(self):
        self.assertTrue(Date().validate(date.today()))

    def test_accepts_time_object(self):
        self.assertTrue(Date(type="TIME").validate(time(12, 30)))

    def test_accepts_correct_string(self):
        self.assertTrue(Date(type="DATE").validate("2025-01-15"))
        self.assertTrue(Date(type="DATETIME").validate("2025-01-15 14:30:00"))

    def test_rejects_bad_string_format(self):
        with self.assertRaises(ValueError):
            Date(type="DATE").validate("01/15/2025")

    def test_rejects_year_out_of_range(self):
        with self.assertRaises(ValueError):
            Date(type="YEAR").validate("1800")
        with self.assertRaises(ValueError):
            Date(type="YEAR").validate("2200")

    def test_year_in_range(self):
        self.assertTrue(Date(type="YEAR").validate("2025"))


# ---------------------------------------------------------------------------
# Decimal
# ---------------------------------------------------------------------------
class TestDecimal(unittest.TestCase):

    def test_default_to_sql(self):
        self.assertEqual(Decimal().to_sql(), "DECIMAL(10, 2)")

    def test_custom_to_sql(self):
        self.assertEqual(Decimal(precision=8, scale=4).to_sql(), "DECIMAL(8, 4)")

    def test_scale_exceeds_precision_raises(self):
        with self.assertRaises(ValueError):
            Decimal(precision=4, scale=8).to_sql()

    def test_negative_precision_raises(self):
        with self.assertRaises(ValueError):
            Decimal(precision=-1, scale=2).to_sql()

    def test_negative_scale_raises(self):
        with self.assertRaises(ValueError):
            Decimal(precision=10, scale=-1).to_sql()

    def test_validate_value_ok(self):
        self.assertTrue(Decimal().validate("12.50"))
        self.assertTrue(Decimal().validate(12.50))
        self.assertTrue(Decimal().validate(12))

    def test_validate_rejects_garbage(self):
        with self.assertRaises(TypeError):
            Decimal().validate("not a number")


if __name__ == "__main__":
    unittest.main()
