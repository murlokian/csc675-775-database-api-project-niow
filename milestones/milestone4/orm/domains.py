"""
orm/domains.py

Domain-level ORM methods for the Food Fight Milestone 3 business rules.

This file intentionally does not execute raw SQL.  Each method expresses the
business-rule workflow using a Base-style repository object.  The expected Base
object may implement methods such as:

    find_one(table, filters=None, **kwargs)
    find_many(table, filters=None, **kwargs)
    count(table, filters=None, **kwargs)
    sum(table, column, filters=None, **kwargs)
    insert(table, data, **kwargs)
    update(table, filters, data, **kwargs)
    delete(table, filters=None, **kwargs)
    upsert(table, data, keys, **kwargs)

If your project's Base class uses different names, update only the small helper
methods in BaseGateway below.  The domain methods can stay the same.
"""

from __future__ import annotations

from dataclasses import dataclass
from datetime import date, datetime, timedelta, timezone
from typing import Any, Dict, Iterable, List, Optional, Sequence, Tuple


class DomainRuleError(ValueError):
    """Raised when a domain/business rule would be violated."""


@dataclass(frozen=True)
class QuerySpec:
    """
    Fallback return object used when the injected Base object does not implement
    a requested method.  This keeps the file safe for dry review and makes the
    intended Base operation explicit without running raw SQL.
    """

    action: str
    table: str
    filters: Optional[Dict[str, Any]] = None
    data: Optional[Dict[str, Any]] = None
    column: Optional[str] = None
    keys: Optional[Sequence[str]] = None
    extra: Optional[Dict[str, Any]] = None


class BaseGateway:
    """
    Small adapter around the project's Base methods.

    The professor's requirement is that the business rules are represented in
    the ORM layer rather than by writing and executing SQL queries here.  This
    gateway centralizes every call to Base, so the rest of the file reads like a
    domain/service layer instead of SQL.
    """

    def __init__(self, base: Any):
        self.base = base

    def _call(self, names: Sequence[str], fallback: QuerySpec, *args: Any, **kwargs: Any) -> Any:
        for name in names:
            method = getattr(self.base, name, None)
            if callable(method):
                return method(*args, **kwargs)
        return fallback

    def find_one(self, table: str, filters: Optional[Dict[str, Any]] = None, **kwargs: Any) -> Any:
        return self._call(
            ("find_one", "get_one", "get", "select_one"),
            QuerySpec("find_one", table, filters=filters, extra=kwargs),
            table,
            filters or {},
            **kwargs,
        )

    def find_many(self, table: str, filters: Optional[Dict[str, Any]] = None, **kwargs: Any) -> Any:
        return self._call(
            ("find_many", "get_many", "all", "select"),
            QuerySpec("find_many", table, filters=filters, extra=kwargs),
            table,
            filters or {},
            **kwargs,
        )

    def exists(self, table: str, filters: Optional[Dict[str, Any]] = None, **kwargs: Any) -> bool:
        result = self._call(
            ("exists",),
            QuerySpec("exists", table, filters=filters, extra=kwargs),
            table,
            filters or {},
            **kwargs,
        )
        if isinstance(result, QuerySpec):
            return False
        return bool(result)

    def count(self, table: str, filters: Optional[Dict[str, Any]] = None, **kwargs: Any) -> int:
        result = self._call(
            ("count",),
            QuerySpec("count", table, filters=filters, extra=kwargs),
            table,
            filters or {},
            **kwargs,
        )
        if isinstance(result, QuerySpec) or result is None:
            return 0
        return int(result)

    def sum(self, table: str, column: str, filters: Optional[Dict[str, Any]] = None, **kwargs: Any) -> int:
        result = self._call(
            ("sum", "sum_column"),
            QuerySpec("sum", table, filters=filters, column=column, extra=kwargs),
            table,
            column,
            filters or {},
            **kwargs,
        )
        if isinstance(result, QuerySpec) or result is None:
            return 0
        return int(result)

    def insert(self, table: str, data: Dict[str, Any], **kwargs: Any) -> Any:
        return self._call(
            ("insert", "create", "add"),
            QuerySpec("insert", table, data=data, extra=kwargs),
            table,
            data,
            **kwargs,
        )

    def update(self, table: str, filters: Dict[str, Any], data: Dict[str, Any], **kwargs: Any) -> Any:
        return self._call(
            ("update", "modify"),
            QuerySpec("update", table, filters=filters, data=data, extra=kwargs),
            table,
            filters,
            data,
            **kwargs,
        )

    def delete(self, table: str, filters: Dict[str, Any], **kwargs: Any) -> Any:
        return self._call(
            ("delete", "remove"),
            QuerySpec("delete", table, filters=filters, extra=kwargs),
            table,
            filters,
            **kwargs,
        )

    def upsert(self, table: str, data: Dict[str, Any], keys: Sequence[str], **kwargs: Any) -> Any:
        return self._call(
            ("upsert", "insert_or_update"),
            QuerySpec("upsert", table, data=data, keys=keys, extra=kwargs),
            table,
            data,
            keys,
            **kwargs,
        )


class FoodFightDomains:
    """ORM domain methods for M3 business rules."""

    USERS = "Users"
    FRIENDSHIPS = "Friendships"
    BLOCKS = "Blocks"
    LIKES = "Likes"
    GAMES = "Games"
    DUELS = "Duels"
    COOKOFFS = "CookOffs"
    PARTICIPANTS = "Participants"
    SUBMISSIONS = "Submissions"
    VOTES = "Votes"
    USERACHIEVEMENTS = "UserAchievements"
    ACHIEVEMENTS = "Achievements"
    RECIPEINGREDIENTS = "RecipeIngredients"
    CHALLENGES = "Challenges"
    RECIPES = "Recipes"
    LOGINS = "Logins"
    NOTIFICATIONS = "Notifications"
    COOKLOG = "CookLogs"
    MONTHLY_COOKING_SUMMARY = "MonthlyCookingSummary"
    COMMENTS = "Comments"
    SCORINGRULES = "ScoringRules"

    def __init__(self, base: Any):
        self.db = BaseGateway(base)


    # shared helpers for implemented rules
    @staticmethod
    def _now() -> datetime:
        return datetime.now(timezone.utc)

    @staticmethod
    def _canonical_user_pair(user_a: int, user_b: int) -> Tuple[int, int]:
        if user_a == user_b:
            raise DomainRuleError("A user relationship must be between two distinct users.")
        return min(user_a, user_b), max(user_a, user_b)

    @staticmethod
    def _previous_month_window(today: Optional[date] = None) -> Tuple[date, date]:
        today = today or date.today()
        first_this_month = today.replace(day=1)
        last_previous_month = first_this_month - timedelta(days=1)
        first_previous_month = last_previous_month.replace(day=1)
        return first_previous_month, first_this_month

    def _get_recipe_owner(self, recipe_id: int) -> Optional[int]:
        recipe = self.db.find_one(self.RECIPES, {"recipe_id": recipe_id})
        if isinstance(recipe, dict):
            return recipe.get("user_id")
        return getattr(recipe, "user_id", None)

    def _get_participant(self, participant_id: int) -> Any:
        return self.db.find_one(self.PARTICIPANTS, {"participant_id": participant_id})

    def _participant_user_id(self, participant: Any) -> Optional[int]:
        if isinstance(participant, dict):
            return participant.get("user_id")
        return getattr(participant, "user_id", None)

    def _participant_game_id(self, participant: Any) -> Optional[int]:
        if isinstance(participant, dict):
            return participant.get("game_id")
        return getattr(participant, "game_id", None)

    def _submission(self, submission_id: int) -> Any:
        return self.db.find_one(self.SUBMISSIONS, {"submission_id": submission_id})

    def _submission_participant_id(self, submission: Any) -> Optional[int]:
        if isinstance(submission, dict):
            return submission.get("participant_id")
        return getattr(submission, "participant_id", None)

    def _submission_game_id(self, submission: Any) -> Optional[int]:
        if isinstance(submission, dict):
            return submission.get("game_id")
        return getattr(submission, "game_id", None)

    def _blocked_between(self, user_a: Optional[int], user_b: Optional[int]) -> bool:
        if user_a is None or user_b is None:
            return False
        return self.db.exists(
            self.BLOCKS,
            {"or": [
                {"requester_id": user_a, "target_id": user_b},
                {"requester_id": user_b, "target_id": user_a},
            ]},
        )

    # -------------------------------------------------------------------------
    # Rule 1: User Relationship Integrity
    # -------------------------------------------------------------------------

    def create_friendship(self, user_id_a: int, user_id_b: int, status: str = "pending", **extra: Any) -> Any:
        """Create an undirected friendship using canonical user ordering."""
        user_id_a, user_id_b = self._canonical_user_pair(user_id_a, user_id_b)
        return self.db.insert(
            self.FRIENDSHIPS,
            {
                "user_id_a": user_id_a,
                "user_id_b": user_id_b,
                "status": status,
                "created_at": extra.pop("created_at", self._now()),
                **extra,
            },
        )

    def create_block(self, requester_id: int, target_id: int, **extra: Any) -> Any:
        """Create a directed block between two distinct users."""
        if requester_id == target_id:
            raise DomainRuleError("A user cannot block themself.")
        return self.db.insert(
            self.BLOCKS,
            {
                "requester_id": requester_id,
                "target_id": target_id,
                "created_at": extra.pop("created_at", self._now()),
                **extra,
            },
        )

    # -------------------------------------------------------------------------
    # Rule 2: Recipe Interaction Integrity
    # -------------------------------------------------------------------------

    def like_recipe(self, user_id: int, recipe_id: int) -> Any:
        """
        Like or re-like a recipe.

        If a soft-deleted like exists, reactivate it.  Otherwise insert a new
        active like.  The domain layer treats removed_at=NULL as active.
        """
        existing = self.db.find_one(self.LIKES, {"user_id": user_id, "recipe_id": recipe_id})
        removed_at = existing.get("removed_at") if isinstance(existing, dict) else getattr(existing, "removed_at", None)
        if existing and removed_at is not None:
            return self.db.update(
                self.LIKES,
                {"user_id": user_id, "recipe_id": recipe_id},
                {"removed_at": None, "created_at": self._now()},
            )
        if existing and removed_at is None:
            raise DomainRuleError("An active like already exists for this user and recipe.")
        return self.db.insert(
            self.LIKES,
            {"user_id": user_id, "recipe_id": recipe_id, "created_at": self._now(), "removed_at": None},
        )

    def unlike_recipe(self, user_id: int, recipe_id: int) -> Any:
        """Soft-delete a like by setting removed_at."""
        return self.db.update(
            self.LIKES,
            {"user_id": user_id, "recipe_id": recipe_id, "removed_at": None},
            {"removed_at": self._now()},
        )

    # -------------------------------------------------------------------------
    # Rule 3: Game Type Structural Enforcement
    # -------------------------------------------------------------------------

    def add_participant(self, participant_id: int, game_id: int, user_id: int, **extra: Any) -> Any:
        """Add participant while enforcing Duel participant cap."""
        duel = self.db.find_one(self.DUELS, {"game_id": game_id})
        if duel:
            limit = duel.get("max_participants", 2) if isinstance(duel, dict) else getattr(duel, "max_participants", 2)
            if limit is None:
                limit = 2
            existing_count = self.db.count(self.PARTICIPANTS, {"game_id": game_id})
            if existing_count >= int(limit):
                raise DomainRuleError("A Duel cannot exceed its participant limit.")
        return self.db.insert(
            self.PARTICIPANTS,
            {
                "participant_id": participant_id,
                "game_id": game_id,
                "user_id": user_id,
                "joined_at": extra.pop("joined_at", self._now()),
                **extra,
            },
        )

    def close_cookoff_and_count_votes(self, game_id: int, end_at: Optional[datetime] = None) -> Any:
        """Close a CookOff only after it has at least one submission, then apply scores."""
        cookoff = self.db.find_one(self.COOKOFFS, {"game_id": game_id})
        if cookoff:
            submission_count = self.db.count(self.SUBMISSIONS, {"game_id": game_id})
            if submission_count <= 0:
                raise DomainRuleError("A CookOff cannot be closed before it has at least one submission.")
        self.apply_game_scores(game_id)
        return self.db.update(self.GAMES, {"game_id": game_id}, {"end_at": end_at or self._now()})

    # -------------------------------------------------------------------------
    # Rule 4 and Rule 10: Achievement uniqueness and cook eligibility
    # -------------------------------------------------------------------------

    def award_achievement(self, user_id: int, achievement_id: int, earned_at: Optional[datetime] = None) -> Any:
        """Award a non-repeatable achievement if the user is eligible."""
        if self.db.exists(self.USERACHIEVEMENTS, {"user_id": user_id, "achievement_id": achievement_id}):
            raise DomainRuleError("This achievement has already been awarded to this user.")

        achievement = self.db.find_one(self.ACHIEVEMENTS, {"achievement_id": achievement_id})
        threshold = achievement.get("cooklog_threshold") if isinstance(achievement, dict) else getattr(achievement, "cooklog_threshold", None)
        if threshold is not None:
            total_cooks = self.db.sum(self.COOKLOG, "cook_count", {"account_id": user_id})
            if total_cooks < int(threshold):
                raise DomainRuleError("The user does not satisfy the CookLog threshold for this achievement.")

        return self.db.insert(
            self.USERACHIEVEMENTS,
            {"user_id": user_id, "achievement_id": achievement_id, "earned_at": earned_at or self._now()},
        )

    # -------------------------------------------------------------------------
    # Rule 5 and Rule 11: Voting interaction integrity
    # -------------------------------------------------------------------------

    def cast_vote(self, participant_id: int, submission_id: int, value: int = 1) -> Any:
        """Cast a vote only if it is not self-voting and not blocked."""
        voter = self._get_participant(participant_id)
        submission = self._submission(submission_id)
        owner_participant_id = self._submission_participant_id(submission)
        if owner_participant_id == participant_id:
            raise DomainRuleError("A participant cannot vote on their own submission.")

        owner = self._get_participant(owner_participant_id) if owner_participant_id is not None else None
        voter_user_id = self._participant_user_id(voter)
        owner_user_id = self._participant_user_id(owner)
        if self._blocked_between(voter_user_id, owner_user_id):
            raise DomainRuleError("A vote cannot be recorded between blocked users.")

        return self.db.insert(
            self.VOTES,
            {"participant_id": participant_id, "submission_id": submission_id, "value": value, "voted_at": self._now()},
        )

    # -------------------------------------------------------------------------
    # Rule 6: Recipe ingredient uniqueness
    # -------------------------------------------------------------------------

    def add_recipe_ingredient(self, recipe_id: int, ingredient_id: int, quantity: Any = None, unit: Optional[str] = None) -> Any:
        """Add an ingredient once per recipe."""
        if self.db.exists(self.RECIPEINGREDIENTS, {"recipe_id": recipe_id, "ingredient_id": ingredient_id}):
            raise DomainRuleError("This ingredient already exists on the recipe.")
        return self.db.insert(
            self.RECIPEINGREDIENTS,
            {"recipe_id": recipe_id, "ingredient_id": ingredient_id, "quantity": quantity, "unit": unit},
        )

    # -------------------------------------------------------------------------
    # Rule 7: Challenge date integrity
    # -------------------------------------------------------------------------

    def create_challenge(self, game_id: int, begin_at: datetime, end_at: datetime, **extra: Any) -> Any:
        """Create a challenge with a valid date range."""
        self._validate_challenge_dates(begin_at, end_at)
        return self.db.insert(self.CHALLENGES, {"game_id": game_id, "begin_at": begin_at, "end_at": end_at, **extra})

    def update_challenge_dates(self, game_id: int, begin_at: datetime, end_at: datetime) -> Any:
        """Update challenge dates while preserving end_at > begin_at."""
        self._validate_challenge_dates(begin_at, end_at)
        return self.db.update(self.CHALLENGES, {"game_id": game_id}, {"begin_at": begin_at, "end_at": end_at})

    @staticmethod
    def _validate_challenge_dates(begin_at: datetime, end_at: datetime) -> None:
        if begin_at is None or end_at is None:
            raise DomainRuleError("Challenge begin_at and end_at are required.")
        if end_at <= begin_at:
            raise DomainRuleError("Challenge end_at must be later than begin_at.")

    # -------------------------------------------------------------------------
    # Rule 8: Deleting a user anonymizes recipes and cleans dependent state
    # -------------------------------------------------------------------------

    def delete_user_with_recipe_anonymization(self, user_id: int) -> List[Any]:
        """
        Delete user workflow: anonymize recipes, clean sessions/notifications,
        then delete the user record.
        """
        operations = [
            self.db.update(self.RECIPES, {"user_id": user_id}, {"user_id": None}),
            self.db.delete(self.LOGINS, {"user_id": user_id}),
            self.db.delete(self.NOTIFICATIONS, {"user_id": user_id}),
            self.db.delete(self.USERS, {"user_id": user_id}),
        ]
        return operations

    # -------------------------------------------------------------------------
    # Rule 9: Monthly cooking summary
    # -------------------------------------------------------------------------

    def compute_monthly_cooking_summary(self, target_start: Optional[date] = None, target_end: Optional[date] = None) -> Any:
        """
        Compute the previous-month summary and upsert one row per account.

        This method relies on Base.find_many for source rows and Base.upsert for
        the summary table.  It does not write a SQL GROUP BY query here.
        """
        if target_start is None or target_end is None:
            target_start, target_end = self._previous_month_window()

        rows = self.db.find_many(
            self.COOKLOG,
            {"last_cooked_at__gte": target_start, "last_cooked_at__lt": target_end},
        )

        # If Base returns a QuerySpec, we cannot aggregate in Python, so return
        # an upsert spec describing the intended operation for review/testing.
        if isinstance(rows, QuerySpec):
            return QuerySpec(
                "aggregate_upsert",
                self.MONTHLY_COOKING_SUMMARY,
                filters={"last_cooked_at__gte": target_start, "last_cooked_at__lt": target_end},
                keys=("account_id", "summary_year", "summary_month"),
                extra={
                    "source_table": self.COOKLOG,
                    "group_by": ["account_id"],
                    "metrics": ["SUM(cook_count)", "COUNT(DISTINCT recipe_id)", "COUNT(multimedia_id)"],
                },
            )

        grouped: Dict[int, Dict[str, Any]] = {}
        for row in rows or []:
            account_id = row.get("account_id") if isinstance(row, dict) else getattr(row, "account_id")
            recipe_id = row.get("recipe_id") if isinstance(row, dict) else getattr(row, "recipe_id")
            cook_count = row.get("cook_count", 0) if isinstance(row, dict) else getattr(row, "cook_count", 0)
            multimedia_id = row.get("multimedia_id") if isinstance(row, dict) else getattr(row, "multimedia_id", None)
            grouped.setdefault(
                account_id,
                {"total_cook_count": 0, "recipes": set(), "media_count": 0},
            )
            grouped[account_id]["total_cook_count"] += int(cook_count or 0)
            grouped[account_id]["recipes"].add(recipe_id)
            if multimedia_id is not None:
                grouped[account_id]["media_count"] += 1

        writes = []
        for account_id, values in grouped.items():
            data = {
                "account_id": account_id,
                "summary_year": target_start.year,
                "summary_month": target_start.month,
                "total_cook_count": values["total_cook_count"],
                "unique_recipes_count": len(values["recipes"]),
                "media_count": values["media_count"],
                "created_at": self._now(),
            }
            writes.append(
                self.db.upsert(
                    self.MONTHLY_COOKING_SUMMARY,
                    data,
                    keys=("account_id", "summary_year", "summary_month"),
                )
            )
        return writes

    def validate_cooklog_entry(self, account_id: int, recipe_id: int, cook_count: int, last_cooked_at: datetime) -> None:
        if account_id is None or recipe_id is None:
            raise DomainRuleError("CookLog entries require account_id and recipe_id.")
        if last_cooked_at is None:
            raise DomainRuleError("CookLog entries require last_cooked_at.")
        if cook_count <= 0:
            raise DomainRuleError("CookLog cook_count must be positive.")

    # -------------------------------------------------------------------------
    # Rule 11: Blocked likes/comments
    # -------------------------------------------------------------------------

    def create_comment(self, comment_id: int, user_id: int, recipe_id: int, content: str, **extra: Any) -> Any:
        owner_id = self._get_recipe_owner(recipe_id)
        if self._blocked_between(user_id, owner_id):
            raise DomainRuleError("A comment cannot be recorded between blocked users.")
        return self.db.insert(
            self.COMMENTS,
            {
                "comment_id": comment_id,
                "user_id": user_id,
                "recipe_id": recipe_id,
                "content": content,
                "created_at": extra.pop("created_at", self._now()),
                **extra,
            },
        )

    def like_recipe_with_block_check(self, user_id: int, recipe_id: int) -> Any:
        owner_id = self._get_recipe_owner(recipe_id)
        if self._blocked_between(user_id, owner_id):
            raise DomainRuleError("A like cannot be recorded between blocked users.")
        return self.like_recipe(user_id, recipe_id)

    # -------------------------------------------------------------------------
    # Rule 12: Recipe ownership integrity
    # -------------------------------------------------------------------------

    def update_recipe_as_owner(self, acting_user_id: int, recipe_id: int, changes: Dict[str, Any]) -> Any:
        owner_id = self._get_recipe_owner(recipe_id)
        if owner_id != acting_user_id:
            raise DomainRuleError("Only the recipe owner can update this recipe.")
        return self.db.update(self.RECIPES, {"recipe_id": recipe_id}, changes)

    def delete_recipe_as_owner(self, acting_user_id: int, recipe_id: int) -> Any:
        owner_id = self._get_recipe_owner(recipe_id)
        if owner_id != acting_user_id:
            raise DomainRuleError("Only the recipe owner can delete this recipe.")
        return self.db.delete(self.RECIPES, {"recipe_id": recipe_id})

    # -------------------------------------------------------------------------
    # Rule 13: Score calculation integrity
    # -------------------------------------------------------------------------

    def get_scoring_rule_points(self, action_name: str, game_type: str, default: int = 0) -> int:
        rule = self.db.find_one(self.SCORINGRULES, {"action_name": action_name, "game_type": game_type})
        if isinstance(rule, dict):
            return int(rule.get("points", default))
        points = getattr(rule, "points", default)
        return int(points if points is not None else default)

    def apply_game_scores(self, game_id: int, action_name: str = "VOTE") -> Any:
        """Calculate submission scores from Votes and ScoringRules."""
        game = self.db.find_one(self.GAMES, {"game_id": game_id})
        game_type = game.get("type") if isinstance(game, dict) else getattr(game, "type", None)
        points = self.get_scoring_rule_points(action_name, game_type or "", default=1)
        submissions = self.db.find_many(self.SUBMISSIONS, {"game_id": game_id})

        if isinstance(submissions, QuerySpec):
            return QuerySpec(
                "calculate_scores",
                self.SUBMISSIONS,
                filters={"game_id": game_id},
                extra={"score_source": self.VOTES, "scoring_rule_points": points, "action_name": action_name},
            )

        updates = []
        for submission in submissions or []:
            submission_id = submission.get("submission_id") if isinstance(submission, dict) else getattr(submission, "submission_id")
            votes = self.db.find_many(self.VOTES, {"submission_id": submission_id})
            total_vote_value = 0
            if not isinstance(votes, QuerySpec):
                for vote in votes or []:
                    total_vote_value += int(vote.get("value", 0) if isinstance(vote, dict) else getattr(vote, "value", 0))
            updates.append(
                self.db.update(
                    self.SUBMISSIONS,
                    {"submission_id": submission_id},
                    {"score": total_vote_value * points},
                )
            )
        return updates

    # -------------------------------------------------------------------------
    # Rule 14: Submission ownership and consistency
    # -------------------------------------------------------------------------

    def create_submission(self, submission_id: int, participant_id: int, game_id: int, **extra: Any) -> Any:
        participant = self._get_participant(participant_id)
        participant_game_id = self._participant_game_id(participant)
        if participant_game_id != game_id:
            raise DomainRuleError("Submission game_id must match the participant's game_id.")
        return self.db.insert(
            self.SUBMISSIONS,
            {
                "submission_id": submission_id,
                "participant_id": participant_id,
                "game_id": game_id,
                "created_at": extra.pop("created_at", self._now()),
                **extra,
            },
        )

    # -------------------------------------------------------------------------
    # Rule 15: Automatically award predefined achievements
    # -------------------------------------------------------------------------

    def save_cooklog_entry(
        self,
        account_id: int,
        recipe_id: int,
        cook_count: int,
        first_cooked_at: Optional[datetime] = None,
        last_cooked_at: Optional[datetime] = None,
        multimedia_id: Optional[int] = None,
    ) -> List[Any]:
        """Insert or update a CookLog row and evaluate cooking milestones."""
        last_cooked_at = last_cooked_at or self._now()
        self.validate_cooklog_entry(account_id, recipe_id, cook_count, last_cooked_at)
        data = {
            "account_id": account_id,
            "recipe_id": recipe_id,
            "multimedia_id": multimedia_id,
            "first_cooked_at": first_cooked_at or last_cooked_at,
            "last_cooked_at": last_cooked_at,
            "cook_count": cook_count,
        }
        return [
            self.db.upsert(self.COOKLOG, data, keys=("account_id", "recipe_id")),
            *self.award_cooking_milestones(account_id),
        ]

    def award_cooking_milestones(self, user_id: int, base_code: str = "COOK", step: int = 10) -> List[Any]:
        """
        Award COOK_10, COOK_20, ... achievements when total CookLog count reaches
        the matching milestone.  Achievements are looked up by code.
        """
        total_cooks = self.db.sum(self.COOKLOG, "cook_count", {"account_id": user_id})
        if total_cooks < step:
            return []

        operations = []
        highest_milestone = (total_cooks // step) * step
        for milestone in range(step, highest_milestone + 1, step):
            achievement_code = f"{base_code}_{milestone}"
            achievement = self.db.find_one(self.ACHIEVEMENTS, {"code": achievement_code})
            if not achievement:
                continue
            achievement_id = achievement.get("achievement_id") if isinstance(achievement, dict) else getattr(achievement, "achievement_id", None)
            if achievement_id is None:
                continue
            if not self.db.exists(self.USERACHIEVEMENTS, {"user_id": user_id, "achievement_id": achievement_id}):
                operations.append(
                    self.db.insert(
                        self.USERACHIEVEMENTS,
                        {"user_id": user_id, "achievement_id": achievement_id, "earned_at": self._now()},
                    )
                )
        return operations

