# This file is to perform tests to models such as getting a record, inserting, updating ...
from models.models import Recipe
from models.models import User

# DONT FORGET TO RUN schema.sql AND inserts.sql TO INTERACT PROPERLY WITH DB
# gets the record with id recipe_id = __ from the table Recipe in the database
# recipe1 = Recipe.get(Recipe)