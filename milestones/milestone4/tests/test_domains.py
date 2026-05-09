import unittest
from datetime import datetime
from unittest.mock import MagicMock

from orm.domains import DomainRuleError, FoodFightDomains


class TestFoodFightDomains(unittest.TestCase):

    def setUp(self):
        self.base = MagicMock()
        self.domain = FoodFightDomains(self.base)

    def test_friendship_self_reference_rejected(self):
        with self.assertRaises(DomainRuleError):
            self.domain.create_friendship(1, 1)

    def test_friendship_orders_user_ids(self):
        self.domain.create_friendship(9, 3)

        self.base.insert.assert_called_once()
        table, data = self.base.insert.call_args.args

        self.assertEqual(table, "Friendships")
        self.assertEqual(data["user_id_a"], 3)
        self.assertEqual(data["user_id_b"], 9)

    def test_block_self_reference_rejected(self):
        with self.assertRaises(DomainRuleError):
            self.domain.create_block(1, 1)

    def test_like_recipe_creates_new_like(self):
        # First find_one call gets recipe owner, second gets existing like.
        self.base.find_one.side_effect = [
            {"recipe_id": 10, "user_id": 2},
            None,
        ]
        self.base.exists.return_value = False

        self.domain.like_recipe(user_id=1, recipe_id=10)

        self.base.insert.assert_called_once()
        table, data = self.base.insert.call_args.args

        self.assertEqual(table, "Likes")
        self.assertEqual(data["user_id"], 1)
        self.assertEqual(data["recipe_id"], 10)
        self.assertIsNone(data["removed_at"])

    def test_like_recipe_reactivates_removed_like(self):
        self.base.find_one.side_effect = [
            {"recipe_id": 10, "user_id": 2},
            {
                "user_id": 1,
                "recipe_id": 10,
                "removed_at": datetime(2026, 5, 1, 10, 0, 0),
            },
        ]
        self.base.exists.return_value = False

        self.domain.like_recipe(user_id=1, recipe_id=10)

        self.base.update.assert_called_once()
        table, filters, data = self.base.update.call_args.args

        self.assertEqual(table, "Likes")
        self.assertEqual(filters, {"user_id": 1, "recipe_id": 10})
        self.assertIsNone(data["removed_at"])

    def test_like_recipe_rejects_existing_active_like(self):
        self.base.find_one.side_effect = [
            {"recipe_id": 10, "user_id": 2},
            {
                "user_id": 1,
                "recipe_id": 10,
                "removed_at": None,
            },
        ]
        self.base.exists.return_value = False

        with self.assertRaises(DomainRuleError):
            self.domain.like_recipe(user_id=1, recipe_id=10)

    def test_like_recipe_rejects_blocked_user(self):
        self.base.find_one.return_value = {"recipe_id": 10, "user_id": 2}
        self.base.exists.return_value = True

        with self.assertRaises(DomainRuleError):
            self.domain.like_recipe(user_id=1, recipe_id=10)

    def test_challenge_invalid_dates_rejected(self):
        with self.assertRaises(DomainRuleError):
            self.domain.create_challenge(
                game_id=1,
                begin_at=datetime(2026, 5, 10, 10, 0, 0),
                end_at=datetime(2026, 5, 1, 10, 0, 0),
            )

    def test_challenge_valid_dates_inserted(self):
        begin_at = datetime(2026, 5, 1, 10, 0, 0)
        end_at = datetime(2026, 5, 10, 10, 0, 0)

        self.domain.create_challenge(
            game_id=1,
            begin_at=begin_at,
            end_at=end_at,
        )

        self.base.insert.assert_called_once()
        table, data = self.base.insert.call_args.args

        self.assertEqual(table, "Challenges")
        self.assertEqual(data["game_id"], 1)
        self.assertEqual(data["begin_at"], begin_at)
        self.assertEqual(data["end_at"], end_at)

    def test_recipe_owner_update_rejected_for_non_owner(self):
        self.base.find_one.return_value = {"recipe_id": 10, "user_id": 1}

        with self.assertRaises(DomainRuleError):
            self.domain.update_recipe_as_owner(
                acting_user_id=2,
                recipe_id=10,
                changes={"title": "New title"},
            )

    def test_recipe_owner_update_allowed_for_owner(self):
        self.base.find_one.return_value = {"recipe_id": 10, "user_id": 1}

        self.domain.update_recipe_as_owner(
            acting_user_id=1,
            recipe_id=10,
            changes={"title": "New title"},
        )

        self.base.update.assert_called_once_with(
            "Recipes",
            {"recipe_id": 10},
            {"title": "New title"},
        )

    def test_recipe_owner_delete_rejected_for_non_owner(self):
        self.base.find_one.return_value = {"recipe_id": 10, "user_id": 1}

        with self.assertRaises(DomainRuleError):
            self.domain.delete_recipe_as_owner(
                acting_user_id=2,
                recipe_id=10,
            )

    def test_recipe_owner_delete_allowed_for_owner(self):
        self.base.find_one.return_value = {"recipe_id": 10, "user_id": 1}

        self.domain.delete_recipe_as_owner(
            acting_user_id=1,
            recipe_id=10,
        )

        self.base.delete.assert_called_once_with(
            "Recipes",
            {"recipe_id": 10},
        )

    def test_duplicate_recipe_ingredient_rejected(self):
        self.base.exists.return_value = True

        with self.assertRaises(DomainRuleError):
            self.domain.add_recipe_ingredient(
                recipe_id=10,
                ingredient_id=5,
            )

    def test_recipe_ingredient_inserted_when_unique(self):
        self.base.exists.return_value = False

        self.domain.add_recipe_ingredient(
            recipe_id=10,
            ingredient_id=5,
            quantity=2,
            unit="cups",
        )

        self.base.insert.assert_called_once()
        table, data = self.base.insert.call_args.args

        self.assertEqual(table, "RecipeIngredients")
        self.assertEqual(data["recipe_id"], 10)
        self.assertEqual(data["ingredient_id"], 5)
        self.assertEqual(data["quantity"], 2)
        self.assertEqual(data["unit"], "cups")


if __name__ == "__main__":
    unittest.main()