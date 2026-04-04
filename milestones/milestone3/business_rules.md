This file must contain at least 15 business rules that:

    are directly tied to the unique features of your project,
    are non-trivial and meaningful,
    and require database-level logic to enforce.

Each business rule must include:

    Purpose: What problem does this rule solve?
    Description: What must the database enforce?
    Challenges: Why is this rule non-trivial?
    Assumptions: Any constraints or assumptions being made.
    Planned Approach: Which database mechanisms are appropriate (triggers, functions, procedures, events, etc.). No SQL code is needed at this point since this document will be accessed by non-tech oriented readers as well.

This file will be reviewed and discussed with the instructor during a team meeting.
Only approved business rules may be implemented in Phase 2.


Rule 1:  a User can not friend themselves
    Purpose: presents corrupt data where a user appears as their own friend
    Description: the database must reject any friendship where the user_id_a And user_id_b are the same 
    Challenges: this cannot be enforced with foreign key alone. It requires a check constraint that compares the two columns before insert
    Assumptions: UserIDs are always a positive integers and are never reused after deletion
    Planned Approach: A trigger on INSERT to the Friendship table that compares both user ID columns and raises an error if they are equal.
Rule 2: A User cannot block themselves
    Purpose: Prevents a self block from corrupting visibility logic. 
    Description: The database must reject any block record where the requested id and the target id are the same
    Challenges: Requires column-level comparison logic that a foreign key cannot provide.
    Assumptions: Block is meant to be a strictly unidirectional action between two distinct users.
    Planned Approach: A CHECK constraint on the Block table or a BEFORE INSERT trigger that raises an error when both IDs match.
Rule 3: A user Cannot like a recipe twice
    Purpose: prevents inflated like counts that would distort recipe rankings and game scoring
    Description: The database must ensure only one active Like record exists per (account_id, recipe_id) pair. A removed Like (where removed_at is set) must not prevent a future re-like
    Challenges: The rule must distinguish between an active like and a previously removed one, so a simple UNIQUE constraint is not sufficient if soft-deletes are used.
    Assumptions: Likes use soft-delete via removed_at rather than hard deletion
    Approach: A  BEFORE INSERT trigger that checks for an existing active Like (where removed_at IS NULL) for the same account and recipe before allowing the insert.
Rule 4: A duel cannot have more than two participants.
    Purpose: A duel is a 1v1. It would break the logic
    Description: The database must reject any participant insert that would bring the count above 2
    Challenges: This requires a count query against the Participant table joined with the Duel table at the time of insert, making it too complex for a simple constraint
    Assumptions: Game type is determined by the existence of a row in the Duel subtype table
    Planned approach:  A BEFORE INSERT trigger on Participant that counts current participants for the game, checks if the game is a Duel, and raises an error if the count is already at two
Rule 5: A CookOff Must Have at Least One Submission Before It Can Close
    Purpose: Closing a CookOff with zero submissions would produce meaningless results and potentially trigger broken scoring
    Description: The database must prevent a Game's end_at timestamp from being set to a past time if the game is a CookOff type and has zero Submission records
    Challenges: This involves checking a related table count and comparing timestamps, which cannot be done with a static constraint
    Assumptions: A game is considered closed when the end_at is set to a datetime in past.
    Planned Approach: A before update trigger the game table that goes off when the end_at is modified.
Rule 6: An Achievement Cannot Be Awarded to the Same Account Twice
    Purpose: prevents duplicate achievements from  inflating a user’s point total or cluttering the profile
    Description: The database must ensure that once an Achievement is awarded to an Account, it cannot be inserted again for the same account
    Challenges: The junction between Account and Achievement must be tracked, and the rule must fire at insert time
    Assumption: Achievements are awarded permanently and are not repeatable
    Planned Approach: A unique constraint on the associative table linking Account and Achievement on (account_id, achievement_id).
Rule 7: A participant cannot vote on their own submission
    Purpose: prevents self voting that would skew results of deuls and cookOffs
    Description: The database must reject any Vote where the participant_id on the Vote matches the participant_id on the Submission being voted on
    Challenges: This requires a join between the Vote and Submission tables at insert time to compare participant ownership
    Assumption: Each submission is owned exactly by only one participant 
    Planned Approach: A BEFORE INSERT trigger on Vote that looks up the Submission's participant_id and compares it to the voter's participant_id, raising an error if they match.
Rule 8: A Recipe's Ingredient List Cannot Contain Duplicate Ingredients
    Purpose: Prevents data errors where the same ingredient appears twice in a recipe with conflicting quantities, which would confuse users and break nutritional calculations.
    Description: The database must ensure each (recipe_id, ingredient_id) pair in RecipeIngredient is unique.
    Challenges: While this could use a UNIQUE constraint, handling updates and merges of duplicate entries requires additional logic
    Assumption: Ingredients are uniquely identified by their ID. Variations in quantity do not justify a second row
    Planned Approach: A composite UNIQUE constraint on (recipe_id, ingredient_id) in the RecipeIngredient table.
Rule 9: A Challenge Must Have an End Date Later Than Its Start Date
    Purpose: A Challenge with an invalid time window would never be completable, breaking streak tracking and achievement awards.
    Description: The database must reject any challenge insert or update where end_at is less than or equal to begin_at.
    Challenges: This requires comparing two columns on the same row, which is straightforward but must be enforced at both insert and update time.
    Assumptions: Both begin_at and end_at are required fields on Challenge
    Planned approach: A CHECK constraint on the Challenge table enforcing end_at > begin_at, backed by a BEFORE INSERT and BEFORE UPDATE trigger for databases where CHECK constraints on datetime columns are not reliably enforced.
Rule 10: Deleting a User Must Anonymize Their Recipes Rather Than Delete Them
    Purpose:  Hard-deleting a user would cascade and remove all their Recipes, breaking Collections that saved those Recipes and removing content from active Games.
    Description: When a User is deleted, the database must set the account_id on all their Recipes to NULL rather than deleting the Recipe rows.
    Challenges: This is a cascading behavior that must override the default FK cascade action. It requires coordinated logic across the User, Account, and Recipe tables.
    Assumptions:Recipes with a NULL account_id are treated as community or anonymous recipes by the application
    Planned approach:  Set the FK on Recipe's account_id to ON DELETE SET NULL, and add a BEFORE DELETE trigger on User that handles any additional cleanup such as removing active sessions and notifications.
Rule 11: A Friendship Must Be Unique and Non-Directional
Rule 12: A User's CookLog Count Must Match Their Cook-Based Achievement Eligibility
Rule 13: A Blocked User Cannot Interact With the Blocker's Content
Rule 14:  A Recipe Cannot Be Added to a Collection That Belongs to a Different User
Rule 15: ScoringRule Points Must Always Be a Positive Value

