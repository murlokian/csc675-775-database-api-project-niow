# Business Rules

---

## 1. User Relationship Integrity

**Purpose:** Ensure that all relationships between Users, Friendships, and Blocks are structurally valid, non-duplicated, and exist only between two distinct Users.

**Description:** The database must enforce that no user can form a Friendship or Block with themselves. Friendship records must also be non-directional and unique. The pair (A, B) and the pair (B, A) must be treated as the same relationship, and only one record may exist. A Block must always be between two different users. Together, these rules ensure the social graph remains logically consistent and free of corrupt self-referencing or mirrored duplicate records that would break friend-based features such as Duel invites, visibility filtering, and notification routing.

**Challenges:** Preventing self-referencing rows and preventing reversed duplicates both require comparing two columns within the same row at insert time. Foreign key constraints alone cannot do this. Enforcing canonical ordering of the two user IDs requires rewriting the incoming values before they are stored, which cannot be done with a check constraint alone.

**Assumptions:** Each user has a unique numeric identifier. Friendships are mutual and undirected. A block between user A and user B is unidirectional in creation but must prevent interaction in both directions.

**Planned Approach:** Add a BEFORE INSERT trigger on Friendships and Blocks that rejects self-referential rows and, for Friendships only, calls a function to sort the IDs into canonical order, where the smaller ID becomes `user_id_a`.

---

## 2. Recipe Interaction Integrity

**Purpose:** Prevents inflated Like counts that would distort Recipe rankings and Game scoring.

**Description:** The database must ensure only one active Like record exists per `(account_id, recipe_id)` pair. A removed Like, where `removed_at` is set, must not prevent a future re-like.

**Challenges:** The rule must distinguish between an active like and a previously removed one, so a simple UNIQUE constraint is not sufficient if soft-deletes are used.

**Assumptions:** Likes use soft-delete via `removed_at` rather than hard deletion.

**Planned Approach:** Add a BEFORE INSERT trigger that checks for an existing active Like, where `removed_at IS NULL`, for the same account and recipe before allowing the insert.

---

## 3. Game Type Structural Enforcement

**Purpose:** Ensure that each game subtype, Duel, CookOff, and Challenge, enforces its own structural rules at the database level so that game results, scoring, and achievement logic always operate on valid and complete game data.

**Description:** The database must enforce the following rules across all game subtypes: a Duel may never have more than two Participants, and a CookOff may not proceed with vote tallying until it has at least one submission.

**Challenges:** The Duel participant cap requires a COUNT query against Participant at insert time joined to the Duel subtype table. It cannot be expressed as a static constraint. The CookOff closing rule requires checking a related table count and a timestamp simultaneously. Self-voting prevention requires comparing participant ownership across two tables at insert time.

**Assumptions:** A game is identified as a Duel, CookOff, or Challenge by the existence of a corresponding row in the respective subtype table. A game is considered closed when `end_at` is set to a datetime that is current or in the past. Each subtype is distinguished by the number.

**Planned Approach:** Add a BEFORE INSERT trigger on Participants that counts existing rows for the referenced game ID. If a matching row exists in Duels, reject the insert if the count is greater than 2. For CookOffs, add a BEFORE UPDATE trigger checking for at least one row in Submissions for the referenced `game_id` before calling `countVotes(game_id)`.

---

## 4. An Achievement Cannot Be Awarded to the Same Account Twice

**Purpose:** Prevents duplicate achievements from inflating a user’s point total or cluttering the profile.

**Description:** The database must ensure that once an Achievement is awarded to an Account, it cannot be inserted again for the same account.

**Challenges:** The junction between Account and Achievement must be tracked, and the rule must fire at insert time.

**Assumptions:** Achievements are awarded permanently and are not repeatable.

**Planned Approach:** Add a unique constraint on the associative table linking Account and Achievement on `(account_id, achievement_id)`.

---

## 5. A Participant Cannot Vote on Their Own Submission

**Purpose:** Prevents self-voting that would skew results of Duels and CookOffs.

**Description:** The database must reject any Vote where the `participant_id` on the Vote matches the `participant_id` on the Submission being voted on.

**Challenges:** This requires a join between the Vote and Submission tables at insert time to compare participant ownership.

**Assumptions:** Each submission is owned by exactly one participant.

**Planned Approach:** Add a BEFORE INSERT trigger on Vote that looks up the Submission's `participant_id` and compares it to the voter's `participant_id`, raising an error if they match.

---

## 6. A Recipe's Ingredient List Cannot Contain Duplicate Ingredients

**Purpose:** Prevents data errors where the same ingredient appears twice in a recipe with conflicting quantities, which would confuse users and break nutritional calculations.

**Description:** The database must ensure each `(recipe_id, ingredient_id)` pair in RecipeIngredient is unique.

**Challenges:** While this could use a UNIQUE constraint, handling updates and merges of duplicate entries requires additional logic.

**Assumptions:** Ingredients are uniquely identified by their ID. Variations in quantity do not justify a second row.

**Planned Approach:** Add a composite UNIQUE constraint on `(recipe_id, ingredient_id)` in the RecipeIngredient table.

---

## 7. A Challenge Must Have an End Date Later Than Its Start Date

**Purpose:** A Challenge with an invalid time window would never be completable, breaking streak tracking and achievement awards.

**Description:** The database must reject any challenge insert or update where `end_at` is less than or equal to `begin_at`.

**Challenges:** This requires comparing two columns on the same row, which is straightforward but must be enforced at both insert and update time.

**Assumptions:** Both `begin_at` and `end_at` are required fields on Challenge.

**Planned Approach:** Add a CHECK constraint on the Challenge table enforcing `end_at > begin_at`, backed by a BEFORE INSERT and BEFORE UPDATE trigger for databases where CHECK constraints on datetime columns are not reliably enforced.

---

## 8. Deleting a User Must Anonymize Their Recipes Rather Than Delete Them

**Purpose:** Hard-deleting a user would cascade and remove all their Recipes, breaking Collections that saved those Recipes and removing content from active Games.

**Description:** When a User is deleted, the database must set the `account_id` on all their Recipes to NULL rather than deleting the Recipe rows.

**Challenges:** This is a cascading behavior that must override the default FK cascade action. It requires coordinated logic across the User, Account, and Recipe tables.

**Assumptions:** Recipes with a NULL `account_id` are treated as community or anonymous recipes by the application.

**Planned Approach:** Set the FK on Recipe's `account_id` to `ON DELETE SET NULL`, and add a BEFORE DELETE trigger on User that handles any additional cleanup such as removing active sessions and notifications.

---

## 9. Monthly Cooking Summary Must Be Computable from CookLog Data

**Purpose:** To ensure that user activity summaries are accurate from stored data.

**Description:** The database must ensure that all CookLog entries include valid timestamps and recipe references so that monthly summaries can be computed correctly.

**Challenges:** This requires enforcing consistency across CookLog count, total `cook_count`, unique recipes, and media count.

**Assumptions:** Each CookLog entry and Submission entry has a valid `last_cooked_at` and `created_at` timestamp, respectively.

**Planned Approach:** Create a scheduled event that executes at the end of every month, aggregates CookLog activity by account for the target month, and stores the computed totals in a MonthlyCookingSummary table to support reporting and consistency checks.

---

## 10. Cook-Based Achievement Eligibility Integrity

**Purpose:** Ensure that achievements tied to cooking activity are awarded only when valid criteria are met.

**Description:** The database must ensure that an achievement is awarded to an account only if the account’s recorded CookLog activity meets or exceeds the required threshold defined for that achievement.

**Challenges:** This rule requires comparing aggregate data, held in CookLog entries, with achievement-specific thresholds at insertion, which cannot be enforced using constraints alone.

**Assumptions:** Each achievement defines a minimum CookLog threshold required for eligibility, and CookLog entries accurately reflect user activity.

**Planned Approach:** Add a BEFORE INSERT trigger on the UserAchievements table that validates the user’s total `cook_count` from CookLog against the achievement’s required threshold.

---

## 11. Blocked Relationship Interaction Integrity

**Purpose:** Prevent invalid interactions between users who are separated by a Block relationship.

**Description:** The database must ensure that no interaction, including Likes, Comments, or Votes, is recorded between two users if a Block relationship exists in either direction.

**Challenges:** This requires resolving content ownership across the Recipes and Submissions tables and checking for block relationships in both directions at insert time across the Likes, Comments, and Votes tables.

**Assumptions:** All content targeted by interactions is tracked to an owning user, and the Blocks table stores both directions using `requester_id` and `target_id`.

**Planned Approach:** Add a BEFORE INSERT trigger on interaction tables that checks if a block exists between the acting user and content owner, or vice versa.

---

## 12. Recipe Ownership Integrity

**Purpose:** Ensure that a recipe can only be modified by the user who owns it.

**Description:** The database must verify, when a recipe record is being updated or deleted, that the acting user matches the `user_id` recorded on the corresponding Recipes table.

**Challenges:** This requires looking up the owner of the recipe from the Recipes table and comparing it against the acting `user_id` passed in at the time of the operation.

**Assumptions:** Every recipe has a single `user_id` FK to Users representing its owner.

**Planned Approach:** Add a BEFORE UPDATE and BEFORE DELETE trigger on the Recipes table that verifies the acting user matches the `user_id` of the targeted recipe.

---

## 13. Score Calculation Integrity

**Purpose:** Ensure that game and submission scores are derived consistently from the scoring rules stored in the database.

**Description:** The database must ensure that points awarded for a game action are computed from the corresponding scoring rule rather than entered or awarded arbitrarily.

**Challenges:** This requires resolving the correct scoring rule by action, cooking interaction, and game subtype, then computing or validating the resulting score before it is stored or displayed.

**Assumptions:** Each score-producing action, such as participating in a Game, maps to one scoring rule, and the ScoringRules table is the definitive source of point values.

**Planned Approach:** Create a procedure that calculates and applies scores to Submissions, Participants, or Game results based on the ScoringRules table. This procedure will also be called upon the conclusion of a CookOff when Votes are tallied and Submissions are ranked.

---

## 14. Submission Ownership and Consistency Integrity

**Purpose:** Ensure all submissions are valid, properly associated with participants, and consistent with the guidelines of their corresponding game.

**Description:** The database must ensure that every submission is linked to a valid Participant and check that the Participant belongs to the same Game as the Submission. Submissions may not reference a game inconsistent with their Participant’s referenced game.

**Challenges:** Requires validating relationships across tables during insertion and checking that a Participant’s `game_id` matches the `game_id` in Submission, which cannot be enforced by FK constraints by themselves.

**Assumptions:** Each Submission is created by exactly one Participant, and each Participant is associated with only one Game. This relationship is the main authority in determining a Submission’s game context.

**Planned Approach:** Add a BEFORE INSERT trigger on Submissions table that verifies that the Participant exists and confirms that the Participant’s `game_id` matches the Submission’s associated game before allowing insertion.

---

## 15. Automatically Award Predefined Achievements

**Purpose:** To drive engagement by rewarding users for consistent cooking activity, reinforcing habitual use of the cook log feature and providing a sense of progression within the app.

**Description:** Whenever the CookLog table is updated and a user's cumulative `cook_count` across all their log entries reaches exactly 10, or a configurable multiple thereof, the system must insert a corresponding row into UserAchievements, recording the `user_id`, the milestone `achievement_id`, and the current timestamp as `earned_at`.

**Challenges:** `cook_count` is stored per `(account_id, recipe_id)` pair, so the milestone must be evaluated against the sum across all of a user's CookLog rows, not a single row value. The trigger must be idempotent: if an achievement has already been awarded for a given milestone tier, it must not be inserted again. The Achievements table uses a unique `code` column, so the correct achievement record must be looked up by code rather than hard-coded ID.

**Assumptions:** The milestone achievement already exists in the Achievements table with a known, stable code value, such as `COOK_10`. `account_id` in CookLog maps 1-to-1 with `user_id` for this requirement. The trigger fires on UPDATE of `cooklog.cook_count` and on INSERT into CookLog.

**Planned Approach:** Implement an AFTER INSERT / AFTER UPDATE trigger on the CookLog table. Inside the trigger, compute the `SUM(cook_count)` for the affected user. If the sum crosses a milestone threshold and no matching row exists yet in UserAchievements for that user and achievement, insert the new achievement record. Use an EXISTS subquery to guard against duplicate awards.
