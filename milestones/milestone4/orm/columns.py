from orm.datatypes import Integer, String, Boolean, Float, Date
from datetime import datetime

SUPPORTED_TYPES = {
    Integer: "INT",
    String: "TEXT",
    Boolean: "TINYINT(1)",
    Float: "FLOAT",
    Date: "DATE",
    datetime: "DATETIME",
}

class Column:

    # __set_name__(), __get__(), and __set__() convert Column into a data descriptor
    # This fixes issues with columns leaking into outputs from Base and needing to add checks everywhere
    def __set_name__(self, owner, name):
        self.name = name
        self.private_name = f"_col_{name}"  # e.g. _col_user_id

    def __get__(self, instance, owner):
        if instance is None:
            return self  # class-level access: User.user_id -> Column object
        return instance.__dict__.get(self.private_name)  # instance access: user.user_id -> value

    def __set__(self, instance, value):
        instance.__dict__[self.private_name] = value  # user.user_id = 5 -> instance._col_user_id = 5

    def __init__(self, column_type, primary_key=False, nullable=True, unique=False, foreign_key=None, default=None, on_delete=None, on_update=None, auto_increment=False):
        self.type = column_type
        self.primary_key = primary_key
        self.nullable = nullable
        self.unique = unique
        self.foreign_key = foreign_key
        self.on_update = on_update
        self.on_delete = on_delete
        self.default = default
        self.auto_increment = auto_increment

    # returns the SQL representation of the column
    # (e.g., "VARCHAR(255) NOT NULL")
    def to_sql(self):
        col_type = self.type

        for python_type, sql_type in SUPPORTED_TYPES.items():
            if col_type is python_type:
                return sql_type

            if isinstance(col_type, python_type):
                if hasattr(col_type, 'type'):
                    t = col_type.type
                    length = getattr(col_type, 'length', None)

                    if length:
                        return f"{t}({length})"
                    return t


                return sql_type

        if hasattr(col_type, '__name__'):
            return col_type.__name__.upper()

        return str(col_type).upper()

    # validates if the column's type is valid
    # (e.g., check against allowed types like INT, VARCHAR, etc.)
    def validate_type(self):
        col_type = self.type

        for python_type in SUPPORTED_TYPES:
            if col_type is python_type or isinstance(col_type, python_type):
                return True

        raise TypeError(
            f"Column type {col_type} is not supported"
        )

    # check if the column is part of a primary key.
    def is_primary_key(self):
        if self.primary_key:
            return True
        return False

    # returns a dictionary representation of the column
    # (e.g., {"type": "VARCHAR", "nullable": True, ...})
    def to_dict(self):
        return {
            "type": self.to_sql(),
            "primary_key": self.primary_key,
            "nullable": self.nullable,
            "unique": self.unique,
            "foreign_key": self.foreign_key,
            "default": self.default,
            "on_delete": self.on_delete,
            "on_update": self.on_update,
            "auto_increment": self.auto_increment,
        }

    # generates the column's constraints as a string
    # (e.g., "NOT NULL", "UNIQUE", "REFERENCES TableName(column_name)")
    def get_constraints(self):
        constraints = []

        # PRIMARY KEY
        if self.primary_key:
            constraints.append("PRIMARY KEY")

        # NOT NULL
        if not self.nullable:
            constraints.append("NOT NULL")

        # UNIQUE
        if self.unique:
            constraints.append("UNIQUE")

        # AUTO_INCREMENT
        if self.auto_increment:
            constraints.append("AUTO_INCREMENT")

        # DEFAULT - only emit when caller explicitly passes a value
        if self.default is not None:
            if isinstance(self.default, str):
                constraints.append(f"DEFAULT '{self.default}'")
            else:
                constraints.append(f"DEFAULT '{self.default}'")

        # REFERENCES - only for string FK refs
        if isinstance(self.foreign_key, str):
            ref = f"REFERENCES {self.foreign_key}"
            if self.on_delete:
                ref += f" ON DELETE {self.on_delete}"
            if self.on_update:
                ref += f" ON UPDATE {self.on_update}"
            constraints.append(ref)

        return " ".join(constraints)

    # check if the column has a foreign key constraint.
    def is_foreign_key(self):
        if self.foreign_key:
            return True
        return False