"""
Domain-level ORM methods for Food Fight Milestone 3 business requirements.
"""
from __future__ import annotations

from datetime import date, datetime, timedelta, timezone
from typing import Any, Dict, List, Optional, Tuple


class DomainRuleError(ValueError):
    """Raised when a domain/business rule would be violated, equivalent of SIGNAL 45000."""
    pass


class FoodFightDomains:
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
        self.db = base

    @staticmethod
    def _now() -> datetime:
        return datetime.now(timezone.utc)

    @staticmethod
    def _field(row: Any, key: str, default: Any = None) -> Any:
        if row is None:
            return default
        if isinstance(row, dict):
            return row.get(key, default)
        return getattr(row, key, default)

    """
    =====================================================================================
       Business Requirement #1: User Relationship Integrity
       Users cannot create Friendships or Blocks with themselves.
       Friendships are undirected, so (A, B) and (B, A) must be stored in one canonical order only.
    =====================================================================================
    """

    @staticmethod
    def _canonical_user_pair(user_a: int, user_b: int) -> Tuple[int, int]:
        if user_a == user_b:
            raise DomainRuleError("Users cannot create a friendship with themselves.")
        return min(user_a, user_b), max(user_a, user_b)

    @staticmethod
    def _previous_month_window(today: date | None = None) -> Tuple[date, date]:
        actual_today = today if today is not None else date.today()
        first_this_month = actual_today.replace(day=1)
        last_previous_month = first_this_month - timedelta(days=1)
        return last_previous_month.replace(day=1), first_this_month

    def _get_recipe_owner(self, recipe_id: int) -> Optional[int]:
        recipe = self.db.find_one(self.RECIPES, {"recipe_id": recipe_id})
        return self._field(recipe, "user_id")

    def _get_participant(self, participant_id: int) -> Any:
        return self.db.find_one(self.PARTICIPANTS, {"participant_id": participant_id})

    def _participant_user_id(self, participant: Any) -> Optional[int]:
        return self._field(participant, "user_id")

    def _participant_game_id(self, participant: Any) -> Optional[int]:
        return self._field(participant, "game_id")

    def _submission(self, submission_id: int) -> Any:
        return self.db.find_one(self.SUBMISSIONS, {"submission_id": submission_id})

    def _submission_participant_id(self, submission: Any) -> Optional[int]:
        return self._field(submission, "participant_id")

    def _blocked_between(self, user_a: Optional[int], user_b: Optional[int]) -> bool:
        if user_a is None or user_b is None:
            return False

        return self.db.exists(
            self.BLOCKS,
            {
                "or": [
                    {"requester_id": user_a, "target_id": user_b},
                    {"requester_id": user_b, "target_id": user_a},
                ]
            },
        )

    def create_friendship(self, user_id_a: int, user_id_b: int, status: str = "pending", **extra: Any) -> Any:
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
        if requester_id == target_id:
            raise DomainRuleError("Users cannot block themselves.")

        return self.db.insert(
            self.BLOCKS,
            {
                "requester_id": requester_id,
                "target_id": target_id,
                "created_at": extra.pop("created_at", self._now()),
                **extra,
            },
        )
    """
    =====================================================================================
       Business Requirement #2: Recipe Interaction Integrity
       Only one active Like may exist for the same User and Recipe.
       Removed Likes can be kept historically and should not prevent a future Like.
       A procedure is called if the same User "re-Likes" the Recipe and the corresponding like_id is updated
    ===================================================================================== 
    """
    def like_recipe(self, user_id: int, recipe_id: int) -> Any:
        owner_id = self._get_recipe_owner(recipe_id)

        if self._blocked_between(user_id, owner_id):
            raise DomainRuleError("Blocked users cannot like this recipe.")

        existing = self.db.find_one(self.LIKES, {"user_id": user_id, "recipe_id": recipe_id})
        removed_at = self._field(existing, "removed_at")

        if existing and removed_at is None:
            raise DomainRuleError("Only one active like may exist for the same user and recipe.")

        if existing and removed_at is not None:
            return self.db.update(
                self.LIKES,
                {"user_id": user_id, "recipe_id": recipe_id},
                {"removed_at": None, "created_at": self._now()},
            )

        return self.db.insert(
            self.LIKES,
            {
                "user_id": user_id,
                "recipe_id": recipe_id,
                "created_at": self._now(),
                "removed_at": None,
            },
        )

    def unlike_recipe(self, user_id: int, recipe_id: int) -> Any:
        return self.db.update(
            self.LIKES,
            {"user_id": user_id, "recipe_id": recipe_id, "removed_at": None},
            {"removed_at": self._now()},
        )

    def add_participant(self, participant_id: int, game_id: int, user_id: int, **extra: Any) -> Any:
        duel = self.db.find_one(self.DUELS, {"game_id": game_id})

        if duel:
            limit = self._field(duel, "max_participants", 2) or 2
            existing_count = self.db.count(self.PARTICIPANTS, {"game_id": game_id})

            if existing_count >= int(limit):
                raise DomainRuleError("Duel participant limit exceeded.")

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

    """
   =====================================================================================
   Business Requirement #3: Game Type Structural Enforcement
   Duels may not exceed their participant cap
   CookOffs may not be closed and tallied unless they have at least one Submission.
    =====================================================================================
    """
    def close_cookoff_and_count_votes(self, game_id: int, end_at: datetime | None = None) -> Any:
        cookoff = self.db.find_one(self.COOKOFFS, {"game_id": game_id})

        if cookoff:
            submission_count = self.db.count(self.SUBMISSIONS, {"game_id": game_id})
            if submission_count == 0:
                raise DomainRuleError("CookOff cannot be closed without at least one submission.")

        self.apply_game_scores(game_id)
        return self.db.update(self.GAMES, {"game_id": game_id}, {"end_at": end_at or self._now()})

    """=====================================================================================
   Business Requirement #4: An Achievement Cannot Be Awarded to the Same Account Twice
   The table already has a primary key on (user_id, achievement_id), adding a
   named UNIQUE constraint makes the rule explicit.
    =====================================================================================
    """
    def award_achievement(self, user_id: int, achievement_id: int, earned_at: datetime | None = None) -> Any:
        if self.db.exists(self.USERACHIEVEMENTS, {"user_id": user_id, "achievement_id": achievement_id}):
            raise DomainRuleError("An achievement cannot be awarded to the same account twice.")

        achievement = self.db.find_one(self.ACHIEVEMENTS, {"achievement_id": achievement_id})
        required_cooks = self._field(achievement, "cooklog_threshold")

        if required_cooks is not None:
            actual_cooks = self.db.sum(self.COOKLOG, "cook_count", {"account_id": user_id})
            if actual_cooks < int(required_cooks):
                raise DomainRuleError("User has not met the cooklog threshold for this achievement.")

        return self.db.insert(
            self.USERACHIEVEMENTS,
            {
                "user_id": user_id,
                "achievement_id": achievement_id,
                "earned_at": earned_at or self._now(),
            },
        )

    """
    =====================================================================================
   Business Requirement #5: A Participant Cannot Vote on Their Own Submission
    ===================================================================================== 
    """
    def cast_vote(self, participant_id: int, submission_id: int, value: int = 1) -> Any:
        submission = self._submission(submission_id)
        owner_participant_id = self._submission_participant_id(submission)

        if owner_participant_id == participant_id:
            raise DomainRuleError("Participants cannot vote on their own submissions.")

        voter = self._get_participant(participant_id)
        owner = self._get_participant(owner_participant_id) if owner_participant_id is not None else None

        voter_user_id = self._participant_user_id(voter)
        owner_user_id = self._participant_user_id(owner)

        if self._blocked_between(voter_user_id, owner_user_id):
            raise DomainRuleError("Blocked users cannot vote on this submission.")

        return self.db.insert(
            self.VOTES,
            {
                "participant_id": participant_id,
                "submission_id": submission_id,
                "value": value,
                "voted_at": self._now(),
            },
        )
    """
    =====================================================================================
   Business Requirement #6: A Recipe's Ingredient List Cannot Contain Duplicate Ingredients
   The table already has a primary key on (ingredient_id, recipe_id, adding a named unique
   constraint makes the rule explicit using the requested order.
    =====================================================================================
    """
    def add_recipe_ingredient(
        self,
        recipe_id: int,
        ingredient_id: int,
        quantity: Any = None,
        unit: str | None = None,
    ) -> Any:
        if self.db.exists(self.RECIPEINGREDIENTS, {"recipe_id": recipe_id, "ingredient_id": ingredient_id}):
            raise DomainRuleError("A recipe's ingredient list cannot contain duplicate ingredients.")

        return self.db.insert(
            self.RECIPEINGREDIENTS,
            {
                "recipe_id": recipe_id,
                "ingredient_id": ingredient_id,
                "quantity": quantity,
                "unit": unit,
            },
        )
    """
    =====================================================================================
   Business Requirement #7: A Challenge Must Have an End Date Later Than Its Start Date
    ===================================================================================== */
    """
    @staticmethod
    def _validate_challenge_dates(begin_at: datetime, end_at: datetime) -> None:
        if begin_at is None or end_at is None:
            raise DomainRuleError("Challenge begin_at and end_at are required.")
        if end_at <= begin_at:
            raise DomainRuleError("Challenge end date must be later than begin date.")

    def create_challenge(self, game_id: int, begin_at: datetime, end_at: datetime, **extra: Any) -> Any:
        self._validate_challenge_dates(begin_at, end_at)
        return self.db.insert(
            self.CHALLENGES,
            {"game_id": game_id, "begin_at": begin_at, "end_at": end_at, **extra},
        )

    def update_challenge_dates(self, game_id: int, begin_at: datetime, end_at: datetime) -> Any:
        self._validate_challenge_dates(begin_at, end_at)
        return self.db.update(
            self.CHALLENGES,
            {"game_id": game_id},
            {"begin_at": begin_at, "end_at": end_at},
        )

    """
    =====================================================================================
   Business Requirement #8: Deleting a User Must Anonymize Their Recipes Rather Than Delete Them
   The Recipes FK already uses ON DELETE SET NULL, and the trigger performs related cleanup.
    =====================================================================================
    """
    def delete_user_with_recipe_anonymization(self, user_id: int) -> List[Any]:
        return [
            self.db.update(self.RECIPES, {"user_id": user_id}, {"user_id": None}),
            self.db.delete(self.LOGINS, {"user_id": user_id}),
            self.db.delete(self.NOTIFICATIONS, {"user_id": user_id}),
            self.db.delete(self.USERS, {"user_id": user_id}),
        ]

    """
    =====================================================================================
   Business Requirement #9: Monthly Cooking Summary Must Be Computable from CookLog Data
    ===================================================================================== 
    """
    def compute_monthly_cooking_summary(
        self,
        target_start: date | None = None,
        target_end: date | None = None,
    ) -> Any:
        if target_start is None or target_end is None:
            target_start, target_end = self._previous_month_window()

        rows = self.db.find_many(
            self.COOKLOG,
            {"last_cooked_at__gte": target_start, "last_cooked_at__lt": target_end},
        )

        grouped: Dict[int, Dict[str, Any]] = {}

        for row in rows or []:
            account_id = self._field(row, "account_id")
            recipe_id = self._field(row, "recipe_id")
            cook_count = self._field(row, "cook_count", 0) or 0
            multimedia_id = self._field(row, "multimedia_id")

            grouped.setdefault(
                account_id,
                {"total_cook_count": 0, "recipes": set(), "media_count": 0},
            )

            grouped[account_id]["total_cook_count"] += int(cook_count)
            grouped[account_id]["recipes"].add(recipe_id)

            if multimedia_id is not None:
                grouped[account_id]["media_count"] += 1

        writes = []

        for account_id, values in grouped.items():
            writes.append(
                self.db.upsert(
                    self.MONTHLY_COOKING_SUMMARY,
                    {
                        "account_id": account_id,
                        "summary_year": target_start.year,
                        "summary_month": target_start.month,
                        "total_cook_count": values["total_cook_count"],
                        "unique_recipes_count": len(values["recipes"]),
                        "media_count": values["media_count"],
                        "created_at": self._now(),
                    },
                    keys=("account_id", "summary_year", "summary_month"),
                )
            )

        return writes

    @staticmethod
    def validate_cooklog_entry(
        account_id: int,
        recipe_id: int,
        cook_count: int,
        last_cooked_at: datetime,
    ) -> None:
        if account_id is None or recipe_id is None:
            raise DomainRuleError("CookLog entries require account_id and recipe_id.")
        if last_cooked_at is None:
            raise DomainRuleError("CookLog requires a cook date.")
        if cook_count <= 0:
            raise DomainRuleError("CookLog requires a positive cook count.")

    def create_comment(self, comment_id: int, user_id: int, recipe_id: int, content: str, **extra: Any) -> Any:
        owner_id = self._get_recipe_owner(recipe_id)

        if self._blocked_between(user_id, owner_id):
            raise DomainRuleError("Blocked users cannot comment on this recipe.")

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

    def update_recipe_as_owner(self, acting_user_id: int, recipe_id: int, changes: Dict[str, Any]) -> Any:
        owner_id = self._get_recipe_owner(recipe_id)

        if owner_id is None or owner_id != acting_user_id:
            raise DomainRuleError("Only the recipe owner may update this recipe.")

        return self.db.update(self.RECIPES, {"recipe_id": recipe_id}, changes)

    def delete_recipe_as_owner(self, acting_user_id: int, recipe_id: int) -> Any:
        owner_id = self._get_recipe_owner(recipe_id)

        if owner_id is None or owner_id != acting_user_id:
            raise DomainRuleError("Only the recipe owner may delete this recipe.")

        return self.db.delete(self.RECIPES, {"recipe_id": recipe_id})

    def get_scoring_rule_points(self, action_name: str, game_type: str, default: int = 0) -> int:
        rule = self.db.find_one(
            self.SCORINGRULES,
            {"action_name": action_name, "game_type": game_type},
        )
        points = self._field(rule, "points", default)
        return int(points if points is not None else default)

    def apply_game_scores(self, game_id: int, action_name: str = "VOTE") -> Any:
        game = self.db.find_one(self.GAMES, {"game_id": game_id})
        game_type = self._field(game, "type", "")

        vote_points = self.get_scoring_rule_points(action_name, game_type or "", default=1)
        submissions = self.db.find_many(self.SUBMISSIONS, {"game_id": game_id})

        updates = []

        for submission in submissions or []:
            submission_id = self._field(submission, "submission_id")
            votes = self.db.find_many(self.VOTES, {"submission_id": submission_id})

            total_vote_value = 0

            for vote in votes or []:
                total_vote_value += int(self._field(vote, "value", 0) or 0)

            updates.append(
                self.db.update(
                    self.SUBMISSIONS,
                    {"submission_id": submission_id},
                    {"score": total_vote_value * vote_points},
                )
            )

        return updates

    """
    =====================================================================================
   Business Requirement #14: Submission Ownership and Consistency Integrity
    =====================================================================================
    """
    def create_submission(self, submission_id: int, participant_id: int, game_id: int, **extra: Any) -> Any:
        participant = self._get_participant(participant_id)
        participant_game_id = self._participant_game_id(participant)

        if participant_game_id != game_id:
            raise DomainRuleError("Submission game_id must match the participant game_id.")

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

    def save_cooklog_entry(
        self,
        account_id: int,
        recipe_id: int,
        cook_count: int,
        first_cooked_at: datetime | None = None,
        last_cooked_at: datetime | None = None,
        multimedia_id: int | None = None,
    ) -> List[Any]:
        resolved_last_cooked_at = last_cooked_at if last_cooked_at is not None else self._now()
        resolved_first_cooked_at = first_cooked_at if first_cooked_at is not None else resolved_last_cooked_at

        self.validate_cooklog_entry(account_id, recipe_id, cook_count, resolved_last_cooked_at)

        data = {
            "account_id": account_id,
            "recipe_id": recipe_id,
            "multimedia_id": multimedia_id,
            "first_cooked_at": resolved_first_cooked_at,
            "last_cooked_at": resolved_last_cooked_at,
            "cook_count": cook_count,
        }

        return [
            self.db.upsert(self.COOKLOG, data, keys=("account_id", "recipe_id")),
            *self.award_cooking_milestones(account_id),
        ]

    def award_cooking_milestones(self, user_id: int, base_code: str = "COOK", step: int = 10) -> List[Any]:
        total_cooks = self.db.sum(self.COOKLOG, "cook_count", {"account_id": user_id})

        if total_cooks < step:
            return []

        operations = []
        highest_milestone = (total_cooks // step) * step

        for milestone in range(step, highest_milestone + 1, step):
            achievement = self.db.find_one(
                self.ACHIEVEMENTS,
                {"code": f"{base_code}_{milestone}"},
            )

            if not achievement:
                continue

            achievement_id = self._field(achievement, "achievement_id")

            if achievement_id is None:
                continue

            if not self.db.exists(self.USERACHIEVEMENTS, {"user_id": user_id, "achievement_id": achievement_id}):
                operations.append(
                    self.db.insert(
                        self.USERACHIEVEMENTS,
                        {
                            "user_id": user_id,
                            "achievement_id": achievement_id,
                            "earned_at": self._now(),
                        },
                    )
                )

        return operations