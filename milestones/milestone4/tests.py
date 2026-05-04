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
# Tests do not need to be formal unit tests, but they must be clear, meaningful, and free of errors.

# DONT FORGET TO RUN schema.sql AND inserts.sql TO INTERACT PROPERLY WITH DB
# gets the record with id recipe_id = __ from the table Recipe in the database
# recipe1 = Recipe.get(Recipe)

from api.db_connectors import MySQL;

# Tests connection to local MySQL server
try:
    connection, cursor = MySQL.instance()

    # basic connection
    cursor.execute("SELECT DATABASE();")
    print("Connected to:", cursor.fetchone())

    # verify tables exist
    cursor.execute("SHOW TABLES;")
    tables = cursor.fetchall()
    print(f"Found {len(tables)} tables:")
    for t in tables:
        print("  ", list(t.values())[0])

    cursor.close()
    connection.close()
    print("Connection closed cleanly")

except Exception as e:
    print("MySQL Local Connection Failed:", e)