
class Column:
    def __init__(self, column_type, primary_key=False, nullable=True, unique=False, foreign_key=None, default=True, on_delete=None, on_update=None, auto_increment=False):
        self.type = column_type
        self.primary_key = primary_key
        self.nullable = nullable
        self.unique = unique
        self.foreign_key = foreign_key
        self.on_update = on_update
        self.on_delete = on_delete
        self.default = default
        self.auto_increment = auto_increment

    # TODO: Implement a method to return the SQL representation of the column (e.g., "VARCHAR(255) NOT NULL")
    def to_sql(self):
        pass

    # TODO: Implement a method to validate if the column's type is valid (e.g., check against allowed types like INT, VARCHAR, etc.)
    def validate_type(self):
        pass

    # check if the column is part of a primary key.
    def is_primary_key(self):
        if self.primary_key:
            return True
        return False

    # TODO: Implement a method to return a dictionary representation of the column (e.g., {"type": "VARCHAR", "nullable": True, ...})
    def to_dict(self):
        pass

    # TODO: Implement a method to generate the column's constraints as a string (e.g., "NOT NULL", "UNIQUE", "REFERENCES TableName(column_name)")
    def get_constraints(self):
        pass

    # check if the column has a foreign key constraint.
    def is_foreign_key(self):
        if self.foreing_key:
            return True
        return False