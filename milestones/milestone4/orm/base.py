from orm.db_connectors import MySQL
from orm.columns import Column


class Base:

    # This variable defines the name of the table in the database
    __tablename__ = None

    # This flag is used to determine whether to update() or insert()
    # when saving

    def __init__(self, **kwargs):
        """Initialize model instance with attributes."""
        for key, value in kwargs.items():
            setattr(self, key, value)

    def save(self):
        """Insert or update the record in the database.

            - If the model instance has an `id`, call `_update()` to update the existing record.
            - Otherwise, call `_insert()` to insert the new record.
            - Ensure connection and cursor management is handled properly (open and close as needed).
        """

        # distinguish between INSERTING a new entry or UPDATING one
        # check if PK is in dictionary and NOTNULL --> UPDATE if so
        # supports both single-column and composite primary keys

        pks = self.primary_keys()

        if pks:
            pk_values = {
                pk: getattr(self, pk, None)
                for pk in pks
            }

            # Only try update if all PK values are present
            if all(value is not None for value in pk_values.values()):
                existing = self.__class__.get(pk_values)
                if existing:
                    return self._update()

        return self._insert()

    def _insert(self):
        """Insert the current instance into the database.

            - Open a new connection and cursor.
            - Construct the `INSERT` SQL query to add the model instance.
            - Ensure the connection and cursor are properly closed after the operation, even if an error occurs.
            - Commit the transaction if successful; rollback if there's an error.
        """
        # INSERT INTO <table> (attributes sep by comma) VALUES
        #                      (placeholders sep by comma)
        table = self.table_descriptor()
        # need to extract keys from the columns (EXCEPT no PKS!!)
        columns = self.columns()
        pk = self.primary_key()
        attributes = []
        values = []
        # attributes = [attr for name, column in columns.items() if not column.is_primary_key()]
        # convert attribute array into one string where they are delimited by a comma

        for name, column in columns.items():

            value = getattr(self, name, None)

            if column.auto_increment and value is None:
                continue

            attributes.append(name)
            values.append(value)

        fields = ", ".join(attributes)
        # passes all attributes into the dictionary and values is updated with appending each returned value to `values` array
        # IMPORTANT DICTIONARY PROPERTY !!!
        # COMPILE TIME: self.__dict__[attr] returns Column class
        # RUN TIME: self.__dict__[attr] returns value assigned to attr

        placeholders = ", ".join(["%s"] * len(attributes))

        query = f"INSERT INTO {table} ({fields}) VALUES ({placeholders})"

        connection, cursor = MySQL.instance()

        try:
            cursor.execute(query, values)
            connection.commit()

            pk_column = columns.get(pk)
            if pk and pk_column and pk_column.auto_increment:
                setattr(self, pk, cursor.lastrowid)  # routes through Column.__set__ correctly

            self.is_new = False
            return self

        except Exception as e:
            connection.rollback()
            raise e

        finally:
            cursor.close()
            connection.close()
        # pass

    # @classmethod
    def _update(self):
        """Update the current instance in the database.

            - Open a new connection and cursor.
            - Construct the `UPDATE` SQL query to modify the existing record.
            - Ensure the connection and cursor are properly closed after the operation, even if an error occurs.
            - Commit the transaction if successful; rollback if there's an error.
        """

        table = self.table_descriptor()
        columns = self.columns()
        pks = self.primary_keys()

        if not pks:
            raise ValueError(f"{self.__class__.__name__} has no primary key defined.")

        attributes = [name for name in columns if name not in pks]

        if not attributes:
            raise ValueError("No non-primary-key fields available to update.")

        set_clause = ", ".join([f"{attr} = %s" for attr in attributes])
        where_clause = " AND ".join([f"{pk} = %s" for pk in pks])

        values = [getattr(self, attr, None) for attr in attributes]
        values.extend([getattr(self, pk) for pk in pks])

        query = f"UPDATE {table} SET {set_clause} WHERE {where_clause}"

        connection, cursor = MySQL.instance()

        try:
            cursor.execute(query, values)
            connection.commit()
            return self

        except Exception as e:
            connection.rollback()
            raise e

        finally:
            cursor.close()
            connection.close()

        # pass

    @classmethod
    def get(cls, *args, **kwargs):
        """Retrieve a record from the database by its ID.

            - Open a connection and cursor.
            - Construct the `SELECT` SQL query to fetch the record by its primary key (`id`).
            - Ensure the connection and cursor are properly closed after the operation.
            - Handle potential exceptions using `try`, `except`, and `finally` blocks.
        """

        table = cls.table_descriptor()
        filters = cls._pk_filter_from_args(*args, **kwargs)

        where_clause = " AND ".join([f"{column} = %s" for column in filters.keys()])
        values = tuple(filters.values())

        query = f"SELECT * FROM {table} WHERE {where_clause}"

        connection, cursor = MySQL.instance()

        try:
            cursor.execute(query, values)
            result = cursor.fetchone()
            return cls(**result) if result else None

        except Exception as e:
            raise e

        finally:
            cursor.close()
            connection.close()

    @classmethod
    def delete(cls, *args, **kwargs):  # id shadows built-in name 'id'
        """Delete a record from the database by its ID.

            - Open a connection and cursor.
            - Construct the `DELETE` SQL query to remove the record by its primary key (`id`).
            - Ensure the connection and cursor are properly closed after the operation.
            - Commit the transaction if successful; rollback if there's an error.
        """

        table = cls.table_descriptor()
        filters = cls._pk_filter_from_args(*args, **kwargs)

        where_clause = " AND ".join([f"{column} = %s" for column in filters.keys()])
        values = tuple(filters.values())

        query = f"DELETE FROM {table} WHERE {where_clause}"

        connection, cursor = MySQL.instance()

        try:
            cursor.execute(query, values)
            connection.commit()
            return cursor.rowcount

        except Exception as e:
            connection.rollback()
            raise e

        finally:
            cursor.close()
            connection.close()

        # pass

    def destroy(self):
        """
        Delete this instance using its primary key values.

        Supports both single-column and composite primary keys.
        """
        filters = {
            pk: getattr(self, pk, None)
            for pk in self.primary_keys()
        }

        if not filters:
            raise ValueError(f"{self.__class__.__name__} has no primary key defined.")

        if any(value is None for value in filters.values()):
            raise ValueError("Cannot delete an instance with missing primary key values.")

        return self.__class__.delete(filters)

    @classmethod
    def all(cls):
        """Retrieve all records of this model from the database.

            - Open a connection and cursor.
            - Construct the `SELECT` SQL query to fetch all records.
            - Ensure the connection and cursor are properly closed after the operation.
            - Return the results as instances of the model.
        """

        table = cls.table_descriptor()

        query = f"SELECT * FROM {table}"

        connection, cursor = MySQL.instance()

        try:
            cursor.execute(query)
            result = cursor.fetchall()
            return [cls(**row) for row in result]

        finally:
            cursor.close()
            connection.close()

        # pass

    @classmethod
    def query(cls, **filters):
        """Query records based on filters.

            - Open a connection and cursor.
            - Construct the `SELECT` SQL query using the provided filters as conditions.
            - Ensure the connection and cursor are properly closed after the operation.
            - Return the results as instances of the model.
        """

        table = cls.table_descriptor()
        where_clause = cls.where(**filters)
        values = tuple(filters.values())
        query = f"SELECT * FROM {table} {where_clause}"

        connection, cursor = MySQL.instance()

        try:
            cursor.execute(query, values)
            results = cursor.fetchall()
            return [cls(**row) for row in results]

        finally:
            cursor.close()
            connection.close()

        # pass

    @classmethod
    def create(cls):
        """Create a table for an existing schema.

            - Open a connection and cursor.
            - Construct the `CREATE TABLE` SQL query using the provided schema.
            - Ensure the connection and cursor are properly closed after the operation.
            - Commit the transaction if successful; rollback if there's an error.
        """

        query = cls.create_schema()

        connection, cursor = MySQL.instance()

        try:
            cursor.execute(query)
            connection.commit()

        except Exception as e:
            connection.rollback()
            raise e

        finally:
            cursor.close()
            connection.close()

        # pass

    @classmethod
    def create_schema(cls):
        """Generate the schema for the model in the database.

            - Open a connection and cursor.
            - Construct the `CREATE SCHEMA` SQL query using the provided descriptor.
            - Ensure the connection and cursor are properly closed after the operation.
            - Commit the transaction if successful; rollback if there's an error.
        """

        table = cls.table_descriptor()
        column_definitions = []

        for name, column in cls.columns().items():
            column_definitions.append(
                f"{name} {column.to_sql()} {column.get_constraints()}".strip()
            )

        columns_sql = ", ".join(column_definitions)
        return f"CREATE TABLE IF NOT EXISTS {table} ({columns_sql})"

        # pass

    @classmethod
    def join(cls, models):
        """Join multiple models to organize your data.

            - Open a connection and cursor.
            - Construct the appropriate `JOIN` SQL query to combine data from multiple models.
            - Ensure the connection and cursor are properly closed after the operation.
            - Return the joined results.
        """

        raise NotImplementedError("join isn't implemented, use relationships")
        # pass

    @classmethod
    def where(cls, **conditions):
        """Add WHERE conditions to a query.

            - This method should help in adding WHERE conditions to any SELECT query.
            - Build the WHERE clause dynamically based on the given conditions (e.g., `WHERE column = value`).
            - Return the generated WHERE condition string.
        """

        if not conditions:
            return ""

        clauses = [f"{column} = %s" for column in conditions.keys()]

        return "WHERE " + " AND ".join(clauses)

        # pass

    @classmethod
    def having(cls, **conditions):
        """Add HAVING conditions to a query.

            - This method should help in adding HAVING conditions to a query.
            - Construct the HAVING clause dynamically (useful when performing aggregate functions).
            - Return the generated HAVING condition string.
        """

        if not conditions:
            return ""

        clauses = [f"{column} = %s" for column in conditions.keys()]
        return "HAVING " + " AND ".join(clauses)

        # pass

    @classmethod
    def group_by(cls, *columns):
        """Add GROUP BY clauses to a query.

            - This method should help in adding GROUP BY clauses to any SELECT query.
            - Construct the GROUP BY clause dynamically based on the provided columns (e.g., `GROUP BY column1, column2`).
            - Return the generated GROUP BY condition string.
        """

        if not columns:
            return ""

        return "GROUP BY " + ", ".join(columns)


    @classmethod
    def table_descriptor(cls):
        """
        :return: the name of the table t
        """
        return cls.__tablename__

    @classmethod
    def columns(cls):
        """
        :return: the list of column names
        """
        return {
            name: column
            for name, column in cls.__dict__.items()
            if isinstance(column, Column)
        }

    @classmethod
    def primary_keys(cls):
        """
        Return all primary key attribute names.

        Supports both single-column and composite primary keys.
        """
        return [
            name
            for name, column in cls.columns().items()
            if column.is_primary_key()
        ]


    @classmethod
    def primary_key(cls):
        """
        :return: the primary key attribute name, not the value.
                 for example student_id = 1, will return student_id, not the value 1
        """
        keys = cls.primary_keys()
        return keys[0] if keys else None

    @classmethod
    def _pk_filter_from_args(cls, *args, **kwargs):
        """
        Build a primary-key filter dictionary.

        Supports:
            Model.get(5)
            Model.get(user_id=1, recipe_id=2)
            Model.get({"user_id": 1, "recipe_id": 2})
            Model.delete(1, 2)
            Model.delete(user_id=1, recipe_id=2)
            Model.delete({"user_id": 1, "recipe_id": 2})
        """
        pks = cls.primary_keys()

        if not pks:
            raise ValueError(f"{cls.__name__} has no primary key defined.")

        # Case: get({"a": 1, "b": 2})
        if len(args) == 1 and isinstance(args[0], dict):
            filters = args[0]

        # Case: get(1) for single PK, or get(1, 2) for composite PK
        elif args:
            if len(args) != len(pks):
                raise ValueError(
                    f"{cls.__name__} expects {len(pks)} primary key value(s): {pks}"
                )
            filters = dict(zip(pks, args))

        # Case: get(user_id=1, recipe_id=2)
        else:
            filters = kwargs

        missing = [pk for pk in pks if pk not in filters]
        if missing:
            raise ValueError(f"Missing primary key field(s): {missing}")

        return {pk: filters[pk] for pk in pks}


    """
    TODO: (from ORM lecture)
        - DOUBLE CHECK AND FIX INCONSISTENCIES
    """
    @classmethod
    def resolve_model(cls, model_name):
        try:
            import models.models as model_module
        except ImportError:
            import models as model_module

        return getattr(model_module, model_name, None)

    # Identity map methods from ORM lecture are commented out for now
    # because _identity_map is not currently defined in this Base class.

    # @classmethod
    # def identity_key(cls, pk_value):
    #
    #     return (cls.table_descriptor(), pk_value)
    #
    # @classmethod
    # def get_identity_instance(cls, pk_value):
    #
    #     key = cls.identity_key(pk_value)
    #
    #     return cls._identity_map.get(key)
    #
    # @classmethod
    # def add_identity_instance(cls, obj):
    #
    #     pk = cls.primary_key()
    #
    #     pk_value = getattr(obj, pk, None)
    #
    #     if pk_value is None:
    #         return obj
    #
    #     key = cls.identity_key(pk_value)
    #
    #     cls._identity_map[key] = obj
    #
    #     return obj