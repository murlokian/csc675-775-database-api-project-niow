"""
game.py
=======
Api calls for games
    create_game()
    get_game()
    get_games_by_recipe()
    add_participant_to_game()
    create_submission()
    cast_vote()
    get_game_details()
    close_game()
"""

from datetime import datetime

from orm.db_connectors import MySQL

from models.models import (
    Game,
    Recipe,
    Participant,
    User,
    Submission,
    Vote,
)


# ---------------------------------------------------------------------------
# Private helpers
# ---------------------------------------------------------------------------

def _next_id(table_name: str, id_column: str) -> int:
    """
    Manually gets the next ID for tables where the database primary key
    is not set to AUTO_INCREMENT.

    This is needed because the model may say auto_increment=True, but if
    the actual MySQL table does not have AUTO_INCREMENT, MySQL requires
    us to provide the ID manually.
    """
    connection, cursor = MySQL.instance()

    try:
        cursor.execute(
            f"SELECT COALESCE(MAX({id_column}), 0) + 1 AS next_id FROM {table_name}"
        )
        result = cursor.fetchone()
        return result["next_id"]

    finally:
        cursor.close()
        connection.close()


def _get_game_or_raise(game_id: int) -> Game:
    """Fetch a game by ID or raise RuntimeError if not found."""
    if game_id is None:
        raise ValueError("game_id is required.")

    game = Game.get(game_id)
    if not game:
        raise RuntimeError(f"No game found with game_id={game_id}.")

    return game


def _get_participant_or_raise(participant_id: int) -> Participant:
    """Fetch a participant by ID or raise RuntimeError if not found."""
    if participant_id is None:
        raise ValueError("participant_id is required.")

    participant = Participant.get(participant_id)
    if not participant:
        raise RuntimeError(
            f"No participant found with participant_id={participant_id}."
        )

    return participant


def _get_submission_or_raise(submission_id: int) -> Submission:
    """Fetch a submission by ID or raise RuntimeError if not found."""
    if submission_id is None:
        raise ValueError("submission_id is required.")

    submission = Submission.get(submission_id)
    if not submission:
        raise RuntimeError(
            f"No submission found with submission_id={submission_id}."
        )

    return submission


# ---------------------------------------------------------------------------
# Public API
# ---------------------------------------------------------------------------

def create_game(
    recipe_id: int,
    name: str,
    type: str,
    start_at: datetime = None,
    end_at: datetime = None,
) -> Game:
    """
    Creates a new game linked to a recipe.
    """

    if recipe_id is None:
        raise ValueError("recipe_id is required.")

    recipe = Recipe.get(recipe_id)
    if not recipe:
        raise RuntimeError(f"No recipe found with recipe_id={recipe_id}.")

    name = name.strip() if name else ""
    type = type.strip() if type else ""

    if not name:
        raise ValueError("Game name cannot be empty.")

    if not type:
        raise ValueError("Game type cannot be empty.")

    # CHANGE: save the generated ID before save()
    # because Base._insert() may overwrite it with cursor.lastrowid = 0
    new_game_id = _next_id("Games", "game_id")

    game = Game(
        game_id=new_game_id,
        recipe_id=recipe_id,
        name=name,
        type=type,
        start_at=start_at,
        end_at=end_at,
        created_at=datetime.now(),
    )

    game.save()

    # CHANGE: restore the correct ID after save()
    game.game_id = new_game_id

    return game


def get_game(game_id: int) -> Game:
    """
    Retrieves a game by its primary key.
    """
    return _get_game_or_raise(game_id)


def get_games_by_recipe(recipe_id: int) -> list[Game]:
    """
    Retrieves all games attached to a recipe using ORM relations.
    """

    if recipe_id is None:
        raise ValueError("recipe_id is required.")

    recipe = Recipe.get(recipe_id)
    if not recipe:
        raise RuntimeError(f"No recipe found with recipe_id={recipe_id}.")

    return recipe.games


def add_participant_to_game(game_id: int, user_id: int) -> Participant:
    """
    Adds a user as a participant in a game.
    """

    if game_id is None:
        raise ValueError("game_id is required.")

    if user_id is None:
        raise ValueError("user_id is required.")

    _get_game_or_raise(game_id)

    user = User.get(user_id)
    if not user:
        raise RuntimeError(f"No user found with user_id={user_id}.")

    existing = Participant.query(game_id=game_id, user_id=user_id)
    if existing:
        raise RuntimeError(
            f"User {user_id} is already a participant in game {game_id}."
        )

    # CHANGE: save the generated ID before save()
    new_participant_id = _next_id("Participants", "participant_id")

    participant = Participant(
        participant_id=new_participant_id,
        game_id=game_id,
        user_id=user_id,
        joined_at=datetime.now(),
    )

    participant.save()

    # CHANGE: restore the correct ID after save()
    participant.participant_id = new_participant_id

    return participant


def create_submission(
    participant_id: int,
    game_id: int,
    multimedia_id: int = None,
    score: int = 0,
) -> Submission:
    """
    Creates a submission for a participant in a game.
    """

    if game_id is None:
        raise ValueError("game_id is required.")

    if participant_id is None:
        raise ValueError("participant_id is required.")

    _get_game_or_raise(game_id)
    participant = _get_participant_or_raise(participant_id)

    if participant.game_id != game_id:
        raise RuntimeError(
            "Submission game_id must match the participant's game_id."
        )

    # CHANGE: save the generated ID before save()
    new_submission_id = _next_id("Submissions", "submission_id")

    submission = Submission(
        submission_id=new_submission_id,
        participant_id=participant_id,
        game_id=game_id,
        multimedia_id=multimedia_id,
        score=score,
        created_at=datetime.now(),
    )

    submission.save()

    # CHANGE: restore the correct ID after save()
    submission.submission_id = new_submission_id

    return submission


def cast_vote(
    participant_id: int,
    submission_id: int,
    value: int = 1,
) -> Vote:
    """
    Allows a participant to vote on a submission.

    A participant cannot vote on their own submission.
    """

    if participant_id is None:
        raise ValueError("participant_id is required.")

    if submission_id is None:
        raise ValueError("submission_id is required.")

    participant = _get_participant_or_raise(participant_id)
    submission = _get_submission_or_raise(submission_id)

    if submission.participant_id == participant.participant_id:
        raise RuntimeError("Participants cannot vote on their own submissions.")

    existing = Vote.query(
        participant_id=participant_id,
        submission_id=submission_id,
    )

    if existing:
        raise RuntimeError(
            f"Participant {participant_id} already voted on submission {submission_id}."
        )

    vote = Vote(
        participant_id=participant_id,
        submission_id=submission_id,
        value=value,
        voted_at=datetime.now(),
    )

    vote.save()
    return vote


def get_game_details(game_id: int) -> dict:
    """
    Retrieves a game and its related records using ORM relations.
    """

    game = _get_game_or_raise(game_id)

    return {
        "game": game,
        "participants": game.participants,
        "submissions": game.submissions,
        "challenge": game.challenge,
        "cookoff": game.cookoff,
        "duel": game.duel,
        "invites": game.invites,
    }


def close_game(game_id: int, end_at: datetime = None) -> Game:
    """
    Closes a game by setting its end_at value.
    """

    game = _get_game_or_raise(game_id)

    game.end_at = end_at or datetime.now()
    game.save()

    return game