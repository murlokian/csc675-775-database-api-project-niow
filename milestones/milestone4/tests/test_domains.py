import unittest
from unittest.mock import MagicMock
from orm.domains import FoodFightDomains


class TestFoodFightDomains(unittest.TestCase):

    def setUp(self):
        self.base = MagicMock()
        self.domain = FoodFightDomains(self.base)

    def test_friendship_self_reference_rejected(self):
        with self.assertRaises(ValueError):
            self.domain.create_friendship(1, 1)

    @unittest.skip("Not ready yet")
    def test_friendship_orders_user_ids(self):
        self.domain.create_friendship(9, 3)

        self.base.create.assert_called_once()
        table, data = self.base.create.call_args.args

        self.assertEqual(table, "Friendships")
        self.assertEqual(data["user_id_a"], 3)
        self.assertEqual(data["user_id_b"], 9)

    @unittest.skip("Not ready yet")
    def test_like_recipe_creates_new_like(self):
        self.base.find_one.return_value = None

        self.domain.like_recipe(user_id=1, recipe_id=10)

        self.base.create.assert_called_once()

    def test_like_recipe_reactivates_removed_like(self):
        self.base.find_one.return_value = {
            "user_id": 1,
            "recipe_id": 10,
            "removed_at": "2026-05-01 10:00:00"
        }

        self.domain.like_recipe(user_id=1, recipe_id=10)

        self.base.update.assert_called_once()

    def test_challenge_invalid_dates_rejected(self):
        with self.assertRaises(ValueError):
            self.domain.create_challenge(
                game_id=1,
                begin_at="2026-05-10 10:00:00",
                end_at="2026-05-01 10:00:00"
            )


if __name__ == "__main__":
    unittest.main()