"""
tests_recipes.py
================
Tests for services/recipes.py
"""

import unittest
from tests.base import BaseLoginTestCase, BaseRecipeTestCase, BaseRecipeWithIngredientTestCase
from services.auth import create_user, login_user
from services.recipes import (
    create_recipe,
    get_recipe,
    get_recipes_by_user,
    update_recipe,
    delete_recipe,
    add_ingredient_to_recipe,
    remove_ingredient_from_recipe,
    tag_recipe,
)


# ---------------------------------------------------------------------------
# create_recipe
# ---------------------------------------------------------------------------

class TestCreateRecipe(BaseLoginTestCase):

    def test_create_recipe_returns_recipe(self):
        recipe = create_recipe(self.login.login_id, title="Pasta")
        self.assertIsNotNone(recipe)
        self.assertIsNotNone(recipe.recipe_id)

    def test_create_recipe_assigns_correct_user(self):
        recipe = create_recipe(self.login.login_id, title="Pasta")
        self.assertEqual(recipe.user_id, self.user.user_id)

    def test_create_recipe_missing_title_raises_error(self):
        with self.assertRaises(ValueError):
            create_recipe(self.login.login_id, title=None)

    def test_create_recipe_empty_title_raises_error(self):
        with self.assertRaises(ValueError):
            create_recipe(self.login.login_id, title="   ")

    def test_create_recipe_invalid_session_raises_error(self):
        with self.assertRaises(RuntimeError):
            create_recipe(login_id=999999, title="Pasta")


# ---------------------------------------------------------------------------
# get_recipe
# ---------------------------------------------------------------------------

class TestGetRecipe(BaseRecipeTestCase):

    def test_get_recipe_returns_recipe(self):
        result = get_recipe(self.recipe.recipe_id)
        self.assertEqual(result.recipe_id, self.recipe.recipe_id)

    def test_get_recipe_nonexistent_raises_error(self):
        with self.assertRaises(RuntimeError):
            get_recipe(999999)

    def test_get_recipe_missing_id_raises_error(self):
        with self.assertRaises(ValueError):
            get_recipe(None)


# ---------------------------------------------------------------------------
# get_recipes_by_user
# ---------------------------------------------------------------------------

class TestGetRecipesByUser(BaseLoginTestCase):

    def test_get_recipes_by_user_returns_empty_list(self):
        result = get_recipes_by_user(self.user.user_id)
        self.assertEqual(result, [])

    def test_get_recipes_by_user_returns_all_recipes(self):
        create_recipe(self.login.login_id, title="Pasta")
        create_recipe(self.login.login_id, title="Salad")
        result = get_recipes_by_user(self.user.user_id)
        self.assertEqual(len(result), 2)

    def test_get_recipes_by_user_nonexistent_user_raises_error(self):
        with self.assertRaises(RuntimeError):
            get_recipes_by_user(999999)

    def test_get_recipes_by_user_missing_id_raises_error(self):
        with self.assertRaises(ValueError):
            get_recipes_by_user(None)


# ---------------------------------------------------------------------------
# update_recipe
# ---------------------------------------------------------------------------

class TestUpdateRecipe(BaseRecipeTestCase):

    def test_update_recipe_returns_recipe(self):
        result = update_recipe(self.login.login_id, self.recipe.recipe_id, title="New Title")
        self.assertIsNotNone(result)

    def test_update_recipe_updates_field(self):
        update_recipe(self.login.login_id, self.recipe.recipe_id, title="New Title")
        updated = get_recipe(self.recipe.recipe_id)
        self.assertEqual(updated.title, "New Title")

    def test_update_recipe_empty_title_raises_error(self):
        with self.assertRaises(ValueError):
            update_recipe(self.login.login_id, self.recipe.recipe_id, title="   ")

    def test_update_recipe_invalid_field_raises_error(self):
        with self.assertRaises(ValueError):
            update_recipe(self.login.login_id, self.recipe.recipe_id, user_id=999999)

    def test_update_recipe_wrong_user_raises_permission_error(self):
        other_user = create_user(
            username="other", email="other@example.com", password="Password1",
            first_name="Other", last_name="User"
        )
        other_login = login_user(username="other", password="Password1")
        with self.assertRaises(PermissionError):
            update_recipe(other_login.login_id, self.recipe.recipe_id, title="Hacked")

    def test_update_recipe_nonexistent_raises_error(self):
        with self.assertRaises(RuntimeError):
            update_recipe(self.login.login_id, 999999, title="New Title")


# ---------------------------------------------------------------------------
# delete_recipe
# ---------------------------------------------------------------------------

class TestDeleteRecipe(BaseRecipeTestCase):

    def test_delete_recipe_returns_true(self):
        result = delete_recipe(self.login.login_id, self.recipe.recipe_id)
        self.assertTrue(result)

    def test_delete_recipe_removes_from_db(self):
        delete_recipe(self.login.login_id, self.recipe.recipe_id)
        with self.assertRaises(RuntimeError):
            get_recipe(self.recipe.recipe_id)

    def test_delete_recipe_wrong_user_raises_permission_error(self):
        other_user = create_user(
            username="other", email="other@example.com", password="Password1",
            first_name="Other", last_name="User"
        )
        other_login = login_user(username="other", password="Password1")
        with self.assertRaises(PermissionError):
            delete_recipe(other_login.login_id, self.recipe.recipe_id)

    def test_delete_recipe_nonexistent_raises_error(self):
        with self.assertRaises(RuntimeError):
            delete_recipe(self.login.login_id, 999999)

    def test_delete_recipe_missing_id_raises_error(self):
        with self.assertRaises(ValueError):
            delete_recipe(self.login.login_id, None)


# ---------------------------------------------------------------------------
# add_ingredient_to_recipe
# ---------------------------------------------------------------------------

@unittest.skip("Not ready yet")
class TestAddIngredientToRecipe(BaseRecipeWithIngredientTestCase):

    def test_add_ingredient_returns_recipe_ingredient(self):
        result = add_ingredient_to_recipe(self.login.login_id, self.recipe.recipe_id, self.ingredient.ingredient_id)
        self.assertIsNotNone(result)

    def test_add_ingredient_persists_to_db(self):
        add_ingredient_to_recipe(self.login.login_id, self.recipe.recipe_id, self.ingredient.ingredient_id)
        result = add_ingredient_to_recipe.__module__  # just verifying duplicate raises below
        with self.assertRaises(RuntimeError):
            add_ingredient_to_recipe(self.login.login_id, self.recipe.recipe_id, self.ingredient.ingredient_id)

    def test_add_duplicate_ingredient_raises_error(self):
        add_ingredient_to_recipe(self.login.login_id, self.recipe.recipe_id, self.ingredient.ingredient_id)
        with self.assertRaises(RuntimeError):
            add_ingredient_to_recipe(self.login.login_id, self.recipe.recipe_id, self.ingredient.ingredient_id)

    def test_add_nonexistent_ingredient_raises_error(self):
        with self.assertRaises(RuntimeError):
            add_ingredient_to_recipe(self.login.login_id, self.recipe.recipe_id, 999999)

    def test_add_ingredient_wrong_user_raises_permission_error(self):
        other_user = create_user(
            username="other", email="other@example.com", password="Password1",
            first_name="Other", last_name="User"
        )
        other_login = login_user(username="other", password="Password1")
        with self.assertRaises(PermissionError):
            add_ingredient_to_recipe(other_login.login_id, self.recipe.recipe_id, self.ingredient.ingredient_id)

    def test_add_ingredient_missing_id_raises_error(self):
        with self.assertRaises(ValueError):
            add_ingredient_to_recipe(self.login.login_id, self.recipe.recipe_id, None)


# ---------------------------------------------------------------------------
# remove_ingredient_from_recipe
# ---------------------------------------------------------------------------

@unittest.skip("Not ready yet")
class TestRemoveIngredientFromRecipe(BaseRecipeWithIngredientTestCase):

    def setUp(self):
        super().setUp()
        add_ingredient_to_recipe(self.login.login_id, self.recipe.recipe_id, self.ingredient.ingredient_id)

    def test_remove_ingredient_returns_true(self):
        result = remove_ingredient_from_recipe(self.login.login_id, self.recipe.recipe_id, self.ingredient.ingredient_id)
        self.assertTrue(result)

    def test_remove_ingredient_not_on_recipe_raises_error(self):
        remove_ingredient_from_recipe(self.login.login_id, self.recipe.recipe_id, self.ingredient.ingredient_id)
        with self.assertRaises(RuntimeError):
            remove_ingredient_from_recipe(self.login.login_id, self.recipe.recipe_id, self.ingredient.ingredient_id)

    def test_remove_ingredient_wrong_user_raises_permission_error(self):
        other_user = create_user(
            username="other", email="other@example.com", password="Password1",
            first_name="Other", last_name="User"
        )
        other_login = login_user(username="other", password="Password1")
        with self.assertRaises(PermissionError):
            remove_ingredient_from_recipe(other_login.login_id, self.recipe.recipe_id, self.ingredient.ingredient_id)


# ---------------------------------------------------------------------------
# tag_recipe
# ---------------------------------------------------------------------------

@unittest.skip("Not ready yet")
class TestTagRecipe(BaseRecipeTestCase):

    def test_tag_recipe_returns_recipe_hashtag(self):
        result = tag_recipe(self.login.login_id, self.recipe.recipe_id, "vegan")
        self.assertIsNotNone(result)

    def test_tag_recipe_normalizes_tag_text(self):
        result = tag_recipe(self.login.login_id, self.recipe.recipe_id, "  Vegan  ")
        self.assertEqual(result.hashtag_id, tag_recipe(self.login.login_id,
            create_recipe(self.login.login_id, title="Other").recipe_id, "vegan").hashtag_id)

    def test_tag_duplicate_raises_error(self):
        tag_recipe(self.login.login_id, self.recipe.recipe_id, "vegan")
        with self.assertRaises(RuntimeError):
            tag_recipe(self.login.login_id, self.recipe.recipe_id, "vegan")

    def test_tag_recipe_empty_tag_raises_error(self):
        with self.assertRaises(ValueError):
            tag_recipe(self.login.login_id, self.recipe.recipe_id, "   ")

    def test_tag_recipe_wrong_user_raises_permission_error(self):
        other_user = create_user(
            username="other", email="other@example.com", password="Password1",
            first_name="Other", last_name="User"
        )
        other_login = login_user(username="other", password="Password1")
        with self.assertRaises(PermissionError):
            tag_recipe(other_login.login_id, self.recipe.recipe_id, "vegan")

    def test_tag_recipe_nonexistent_recipe_raises_error(self):
        with self.assertRaises(RuntimeError):
            tag_recipe(self.login.login_id, 999999, "vegan")


if __name__ == "__main__":
    unittest.main()