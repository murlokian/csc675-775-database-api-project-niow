"""
tests/base.py
=============
Base test case classes inherited by all test files in tests/.
These bases are used to avoid having to make the same object
over and over when testing

Each base class provides:
    - default_* dict: reusable default field values for a model
    - tearDown():     cleans up DB records after each test

To add a new base, follow the pattern of existing classes below.
"""

import unittest
from models.models import User, Ingredient
from services.auth import create_user, login_user
from services.recipes import create_recipe

class BaseUserTestCase(unittest.TestCase):

    default_user = dict(
        username="testuser",
        email="test@example.com",
        password="Password1",
        first_name="Test",
        last_name="User",
        profile_image_url="chud.jpg"
    )

    def setUp(self):
        # Clean before each test in case a previous run left data behind
        for user in User.all():
            User.delete(user.user_id)

    def tearDown(self):
        for user in User.all():
            User.delete(user.user_id)


class BaseLoginTestCase(BaseUserTestCase):
    """
    Extends BaseUserTestCase by also creating a user and active login
    before each test. Useful for logout, get_user, delete_user tests
    that require an existing authenticated user.
    """

    def setUp(self):
        super().setUp()
        self.user = create_user(**self.default_user)
        self.login = login_user(
            username=self.default_user["username"],
            password=self.default_user["password"]
        )

    def tearDown(self):
        # Logins with CASCADE on user_id are cleaned up when user is deleted
        for user in User.all():
            User.delete(user.user_id)


class BaseRecipeTestCase(BaseUserTestCase):
    """
    Extends BaseUserTestCase by also creating a user and recipe before each test.
    Useful for get_recipe, update_recipe, delete_recipe, tag_recipe tests.
    """

    default_recipe = dict(
        title="Test Recipe",
        description="A test recipe description",
    )

    def setUp(self):
        super().setUp()
        self.user = create_user(**self.default_user)
        self.recipe = create_recipe(self.user.user_id, **self.default_recipe)

    def tearDown(self):
        # Recipes cascade from user deletion
        for user in User.all():
            User.delete(user.user_id)


class BaseRecipeWithIngredientTestCase(BaseRecipeTestCase):
    """
    Extends BaseRecipeTestCase by also creating an ingredient before each test.
    Useful for add/remove ingredient tests.
    """

    default_ingredient = dict(
        name="Test Ingredient",
    )

    def setUp(self):
        super().setUp()
        self.ingredient = Ingredient(**self.default_ingredient)
        self.ingredient.save()

    def tearDown(self):
        # Ingredients do not cascade from user deletion so must be cleaned up manually
        for ingredient in Ingredient.all():
            Ingredient.delete(ingredient.ingredient_id)
        for user in User.all():
            User.delete(user.user_id)