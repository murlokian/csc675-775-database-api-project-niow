"""
test_game.py
============
Tests for services/game.py.

This follows the same Milestone 4 testing style as test_auth.py
and tests_recipes.py.
"""

import unittest

from tests.base import BaseRecipeTestCase
from services.auth import create_user
from services.game import *
from models.models import Game, Participant, Submission, Vote

# Base test case for games

class BaseGameTestCase(BaseRecipeTestCase):
    """
    Extends BaseRecipeTestCase by also creating a game before each test.
    """

    default_game = dict(
        name="Test Game",
        type="CookOff",
    )

    def setUp(self):
        super().setUp()
        self.game = create_game(
            recipe_id=self.recipe.recipe_id,
            **self.default_game
        )

    def tearDown(self):
        for vote in Vote.all():
            Vote.delete(
                participant_id=vote.participant_id,
                submission_id=vote.submission_id
            )

        for submission in Submission.all():
            Submission.delete(submission.submission_id)

        for participant in Participant.all():
            Participant.delete(participant.participant_id)

        for game in Game.all():
            Game.delete(game.game_id)

        for user in self.user.__class__.all():
            self.user.__class__.delete(user.user_id)


class BaseGameWithParticipantTestCase(BaseGameTestCase):
    """
    Extends BaseGameTestCase by also creating a participant.
    """

    def setUp(self):
        super().setUp()
        self.participant = add_participant_to_game(
            game_id=self.game.game_id,
            user_id=self.user.user_id,
        )


class BaseGameWithSubmissionTestCase(BaseGameWithParticipantTestCase):
    """
    Extends BaseGameWithParticipantTestCase by also creating a submission.
    """

    def setUp(self):
        super().setUp()
        self.submission = create_submission(
            participant_id=self.participant.participant_id,
            game_id=self.game.game_id,
        )


# create_game

class TestCreateGame(BaseRecipeTestCase):

    def test_create_game_returns_game(self):
        game = create_game(
            recipe_id=self.recipe.recipe_id,
            name="Pasta Challenge",
            type="Challenge",
        )

        self.assertIsNotNone(game)
        self.assertIsNotNone(game.game_id)

    def test_create_game_assigns_correct_recipe(self):
        game = create_game(
            recipe_id=self.recipe.recipe_id,
            name="Pasta Challenge",
            type="Challenge",
        )

        self.assertEqual(game.recipe_id, self.recipe.recipe_id)

    def test_create_game_missing_recipe_id_raises_error(self):
        with self.assertRaises(ValueError):
            create_game(
                recipe_id=None,
                name="Pasta Challenge",
                type="Challenge",
            )

    def test_create_game_nonexistent_recipe_raises_error(self):
        with self.assertRaises(RuntimeError):
            create_game(
                recipe_id=999999,
                name="Pasta Challenge",
                type="Challenge",
            )

    def test_create_game_empty_name_raises_error(self):
        with self.assertRaises(ValueError):
            create_game(
                recipe_id=self.recipe.recipe_id,
                name="   ",
                type="Challenge",
            )

    def test_create_game_empty_type_raises_error(self):
        with self.assertRaises(ValueError):
            create_game(
                recipe_id=self.recipe.recipe_id,
                name="Pasta Challenge",
                type="   ",
            )


# get_game

class TestGetGame(BaseGameTestCase):

    def test_get_game_returns_game(self):
        result = get_game(self.game.game_id)
        self.assertEqual(result.game_id, self.game.game_id)

    def test_get_game_nonexistent_raises_error(self):
        with self.assertRaises(RuntimeError):
            get_game(999999)

    def test_get_game_missing_id_raises_error(self):
        with self.assertRaises(ValueError):
            get_game(None)


# get_games_by_recipe

class TestGetGamesByRecipe(BaseRecipeTestCase):

    def test_get_games_by_recipe_returns_empty_list(self):
        result = get_games_by_recipe(self.recipe.recipe_id)
        self.assertEqual(result, [])

    def test_get_games_by_recipe_returns_games(self):
        create_game(
            recipe_id=self.recipe.recipe_id,
            name="Game One",
            type="CookOff",
        )

        create_game(
            recipe_id=self.recipe.recipe_id,
            name="Game Two",
            type="Duel",
        )

        result = get_games_by_recipe(self.recipe.recipe_id)

        self.assertEqual(len(result), 2)
        self.assertEqual(result[0].recipe_id, self.recipe.recipe_id)

    def test_get_games_by_recipe_missing_id_raises_error(self):
        with self.assertRaises(ValueError):
            get_games_by_recipe(None)

    def test_get_games_by_recipe_nonexistent_recipe_raises_error(self):
        with self.assertRaises(RuntimeError):
            get_games_by_recipe(999999)


# add_participant_to_game

class TestAddParticipantToGame(BaseGameTestCase):

    def test_add_participant_returns_participant(self):
        participant = add_participant_to_game(
            game_id=self.game.game_id,
            user_id=self.user.user_id,
        )

        self.assertIsNotNone(participant)
        self.assertIsNotNone(participant.participant_id)

    def test_add_participant_assigns_correct_game(self):
        participant = add_participant_to_game(
            game_id=self.game.game_id,
            user_id=self.user.user_id,
        )

        self.assertEqual(participant.game_id, self.game.game_id)

    def test_add_participant_assigns_correct_user(self):
        participant = add_participant_to_game(
            game_id=self.game.game_id,
            user_id=self.user.user_id,
        )

        self.assertEqual(participant.user_id, self.user.user_id)

    def test_add_duplicate_participant_raises_error(self):
        add_participant_to_game(
            game_id=self.game.game_id,
            user_id=self.user.user_id,
        )

        with self.assertRaises(RuntimeError):
            add_participant_to_game(
                game_id=self.game.game_id,
                user_id=self.user.user_id,
            )

    def test_add_participant_missing_game_id_raises_error(self):
        with self.assertRaises(ValueError):
            add_participant_to_game(
                game_id=None,
                user_id=self.user.user_id,
            )

    def test_add_participant_missing_user_id_raises_error(self):
        with self.assertRaises(ValueError):
            add_participant_to_game(
                game_id=self.game.game_id,
                user_id=None,
            )

    def test_add_participant_nonexistent_game_raises_error(self):
        with self.assertRaises(RuntimeError):
            add_participant_to_game(
                game_id=999999,
                user_id=self.user.user_id,
            )

    def test_add_participant_nonexistent_user_raises_error(self):
        with self.assertRaises(RuntimeError):
            add_participant_to_game(
                game_id=self.game.game_id,
                user_id=999999,
            )


# create_submission

class TestCreateSubmission(BaseGameWithParticipantTestCase):

    def test_create_submission_returns_submission(self):
        submission = create_submission(
            participant_id=self.participant.participant_id,
            game_id=self.game.game_id,
        )

        self.assertIsNotNone(submission)
        self.assertIsNotNone(submission.submission_id)

    def test_create_submission_assigns_correct_participant(self):
        submission = create_submission(
            participant_id=self.participant.participant_id,
            game_id=self.game.game_id,
        )

        self.assertEqual(
            submission.participant_id,
            self.participant.participant_id,
        )

    def test_create_submission_assigns_correct_game(self):
        submission = create_submission(
            participant_id=self.participant.participant_id,
            game_id=self.game.game_id,
        )

        self.assertEqual(submission.game_id, self.game.game_id)

    def test_create_submission_missing_participant_id_raises_error(self):
        with self.assertRaises(ValueError):
            create_submission(
                participant_id=None,
                game_id=self.game.game_id,
            )

    def test_create_submission_missing_game_id_raises_error(self):
        with self.assertRaises(ValueError):
            create_submission(
                participant_id=self.participant.participant_id,
                game_id=None,
            )

    def test_create_submission_nonexistent_participant_raises_error(self):
        with self.assertRaises(RuntimeError):
            create_submission(
                participant_id=999999,
                game_id=self.game.game_id,
            )

    def test_create_submission_nonexistent_game_raises_error(self):
        with self.assertRaises(RuntimeError):
            create_submission(
                participant_id=self.participant.participant_id,
                game_id=999999,
            )


# cast_vote

class TestCastVote(BaseGameWithSubmissionTestCase):

    def setUp(self):
        super().setUp()

        self.other_user = create_user(
            username="otheruser",
            email="other@example.com",
            password="Password1",
            first_name="Other",
            last_name="User",
            profile_image_url="other.jpg",
        )

        self.other_participant = add_participant_to_game(
            game_id=self.game.game_id,
            user_id=self.other_user.user_id,
        )

    def test_cast_vote_returns_vote(self):
        vote = cast_vote(
            participant_id=self.other_participant.participant_id,
            submission_id=self.submission.submission_id,
        )

        self.assertIsNotNone(vote)

    def test_cast_vote_assigns_correct_participant(self):
        vote = cast_vote(
            participant_id=self.other_participant.participant_id,
            submission_id=self.submission.submission_id,
        )

        self.assertEqual(
            vote.participant_id,
            self.other_participant.participant_id,
        )

    def test_cast_vote_assigns_correct_submission(self):
        vote = cast_vote(
            participant_id=self.other_participant.participant_id,
            submission_id=self.submission.submission_id,
        )

        self.assertEqual(vote.submission_id, self.submission.submission_id)

    def test_participant_cannot_vote_on_own_submission(self):
        with self.assertRaises(RuntimeError):
            cast_vote(
                participant_id=self.participant.participant_id,
                submission_id=self.submission.submission_id,
            )

    def test_duplicate_vote_raises_error(self):
        cast_vote(
            participant_id=self.other_participant.participant_id,
            submission_id=self.submission.submission_id,
        )

        with self.assertRaises(RuntimeError):
            cast_vote(
                participant_id=self.other_participant.participant_id,
                submission_id=self.submission.submission_id,
            )

    def test_cast_vote_missing_participant_id_raises_error(self):
        with self.assertRaises(ValueError):
            cast_vote(
                participant_id=None,
                submission_id=self.submission.submission_id,
            )

    def test_cast_vote_missing_submission_id_raises_error(self):
        with self.assertRaises(ValueError):
            cast_vote(
                participant_id=self.other_participant.participant_id,
                submission_id=None,
            )


# get_game_details

class TestGetGameDetails(BaseGameWithSubmissionTestCase):

    def test_get_game_details_returns_related_data(self):
        details = get_game_details(self.game.game_id)

        self.assertIn("game", details)
        self.assertIn("participants", details)
        self.assertIn("submissions", details)
        self.assertIn("challenge", details)
        self.assertIn("cookoff", details)
        self.assertIn("duel", details)
        self.assertIn("invites", details)

    def test_get_game_details_returns_correct_game(self):
        details = get_game_details(self.game.game_id)

        self.assertEqual(details["game"].game_id, self.game.game_id)

    def test_get_game_details_uses_participants_relation(self):
        details = get_game_details(self.game.game_id)

        self.assertEqual(len(details["participants"]), 1)
        self.assertEqual(
            details["participants"][0].game_id,
            self.game.game_id,
        )

    def test_get_game_details_uses_submissions_relation(self):
        details = get_game_details(self.game.game_id)

        self.assertEqual(len(details["submissions"]), 1)
        self.assertEqual(
            details["submissions"][0].game_id,
            self.game.game_id,
        )


# close_game

class TestCloseGame(BaseGameTestCase):

    def test_close_game_sets_end_at(self):
        result = close_game(self.game.game_id)
        self.assertIsNotNone(result.end_at)

    def test_close_game_returns_game(self):
        result = close_game(self.game.game_id)
        self.assertEqual(result.game_id, self.game.game_id)

    def test_close_game_nonexistent_raises_error(self):
        with self.assertRaises(RuntimeError):
            close_game(999999)

    def test_close_game_missing_id_raises_error(self):
        with self.assertRaises(ValueError):
            close_game(None)


if __name__ == "__main__":
    unittest.main()