from api.db_connectors import MySQL
from api.columns import Column

class Base:
    def __init__(self, **kwargs):
        """Initialize model instance with attributes."""
        for key, value in kwargs.items():
            setattr(self, key, value)


    def save(self):
        """Insert or update the record in the database.

        TODO:
            - If the model instance has an `id`, call `_update()` to update the existing record.
            - Otherwise, call `_insert()` to insert the new record.
            - Ensure connection and cursor management is handled properly (open and close as needed).
        """

        # distinguish between INSERTING a new entry or UPDATING one
        # check if PK is in dictionary and NOTNULL --> UPDATE if so

        pk = self.primary_key()

        if pk in self.__dict__ and self.__dict__[pk] is not None:
            print("I am updating......")

        else:
            print("I am inserting......")

        pass

    def _insert(self):
        """Insert the current instance into the database.

        TODO:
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
        attributes = [attr for name, column in columns.items() if not column.is_primary_key()]
        # convert attribute array into one string where they are delimited by a comma
        fields = ", ".join(attributes)
        # passes all attributes into the dictionary and values is updated with appending each returned value to `values` array
        values = [self.__dict__[attr] for attr in attributes]
        # IMPORTANT DICTIONARY PROPERTY !!!
        # COMPILE TIME: self.__dict__[attr] returns Column class
        # RUN TIME: self.__dict__[attr] returns value assigned to attr

        placeholders = ",".join["%s"] * len(attributes)

        query = f"INSERT INTO {table} ({fields} VALUES ({placeholders}))"


        pass

    @classmethod
    def _update(self):
        """Update the current instance in the database.

        TODO:
            - Open a new connection and cursor.
            - Construct the `UPDATE` SQL query to modify the existing record.
            - Ensure the connection and cursor are properly closed after the operation, even if an error occurs.
            - Commit the transaction if successful; rollback if there's an error.
        """
        pass


    @classmethod
    def get(cls, id):
        """Retrieve a record from the database by its ID.

        TODO:
            - Open a connection and cursor.
            - Construct the `SELECT` SQL query to fetch the record by its primary key (`id`).
            - Ensure the connection and cursor are properly closed after the operation.
            - Handle potential exceptions using `try`, `except`, and `finally` blocks.
        """

        # SELECT * FROM <table> WHERE <pk> =
        # ^^ SQL INJECTION ATTACK!
        table = cls.table_descriptor()
        pk = cls.primary_key()

        # query time :D
        query = f"SELECT * FROM {table} WHERE {pk} = %s"

        connection, cursor = MySQL.instance()

        try:
            # exec the query and get any results
            cursor.execute(query, (id,))
            result = cursor.fetchone()
            return cls(**result)
        except Exception as e:
            # handle errors and any rollbacks needed to perform
            raise e

        finally:
            # close connection/components to avoid memory leaks (IMPORTANT !!!!)
            # because we're calling this try/fetch for EVERY method, create a function to handle this and call this
            connection.close()
            cursor.close() #





    @classmethod
    def delete(cls, id):
        """Delete a record from the database by its ID.

        TODO:
            - Open a connection and cursor.
            - Construct the `DELETE` SQL query to remove the record by its primary key (`id`).
            - Ensure the connection and cursor are properly closed after the operation.
            - Commit the transaction if successful; rollback if there's an error.
        """
        pass

    @classmethod
    def all(cls):
        """Retrieve all records of this model from the database.

        TODO:
            - Open a connection and cursor.
            - Construct the `SELECT` SQL query to fetch all records.
            - Ensure the connection and cursor are properly closed after the operation.
            - Return the results as instances of the model.
        """
        pass

    @classmethod
    def query(cls, **filters):
        """Query records based on filters.

        TODO:
            - Open a connection and cursor.
            - Construct the `SELECT` SQL query using the provided filters as conditions.
            - Ensure the connection and cursor are properly closed after the operation.
            - Return the results as instances of the model.
        """
        pass

    @classmethod
    def create(cls):
        """Create a table for an existing schema.

        TODO:
            - Open a connection and cursor.
            - Construct the `CREATE TABLE` SQL query using the provided schema.
            - Ensure the connection and cursor are properly closed after the operation.
            - Commit the transaction if successful; rollback if there's an error.
        """
        pass

    @classmethod
    def create_schema(cls):
        """Generate the schema for the model in the database.

        TODO:
            - Open a connection and cursor.
            - Construct the `CREATE SCHEMA` SQL query using the provided descriptor.
            - Ensure the connection and cursor are properly closed after the operation.
            - Commit the transaction if successful; rollback if there's an error.
        """
        pass

    @classmethod
    def join(cls, models):
        """Join multiple models to organize your data.

        TODO:
            - Open a connection and cursor.
            - Construct the appropriate `JOIN` SQL query to combine data from multiple models.
            - Ensure the connection and cursor are properly closed after the operation.
            - Return the joined results.
        """
        pass

    @classmethod
    def where(cls, **conditions):
        """Add WHERE conditions to a query.

        TODO:
            - This method should help in adding WHERE conditions to any SELECT query.
            - Build the WHERE clause dynamically based on the given conditions (e.g., `WHERE column = value`).
            - Return the generated WHERE condition string.
        """
        pass

    @classmethod
    def having(cls, **conditions):
        """Add HAVING conditions to a query.

        TODO:
            - This method should help in adding HAVING conditions to a query.
            - Construct the HAVING clause dynamically (useful when performing aggregate functions).
            - Return the generated HAVING condition string.
        """
        pass

    @classmethod
    def group_by(cls, *columns):
        """Add GROUP BY clauses to a query.

        TODO:
            - This method should help in adding GROUP BY clauses to any SELECT query.
            - Construct the GROUP BY clause dynamically based on the provided columns (e.g., `GROUP BY column1, column2`).
            - Return the generated GROUP BY condition string.
        """
        pass

    @classmethod
    def table_descriptor(cls):
        """
        :return: the name of the table t
        """
        return cls.__name__


    @classmethod
    def columns(cls):
        """
        :return: the list of column names
        """
        return {name:column for name, column in cls.__dict__.items() if isinstance(column, Column)}


    @classmethod
    def primary_key(cls):
        """
        :return: the primary key attribute name, not the value.
                 for example student_id = 1, will return student_id, not the value 1
        """
        column = cls.columns()
        for name, column in column.items():
            if column.is_primary_key():
                return name
        return None
