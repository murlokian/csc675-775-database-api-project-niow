---------------- Business Rules for CSC 675/775 Database Project: Food Fight - Team Niow ----------------

USE mydb;

DELIMITER $$

/*
 Business Rule 1: User Relationship Integrity
 */
----------Rule 1 implementation Goes here


/*
 Business Rule 2: Recipe Interaction Integrity
 */
----------Rule 2 implementation Goes here


/*
 Business Rule 3: Game Type Structural Enforcement
 */
----------Rule 3 implementation Goes here


/*
 Business Rule 4: An Achievement Cannot be Awarded to the Same Account Twice
 */
----------Rule 4 implementation Goes here


/*
 Business Rule 5: A Participant Cannot Vote on Their Own Submission
 */
----------Rule 5 implementation Goes here


/*
 Business Rule 6: A Recipe's Ingredient List Cannot Duplicate Ingredients
 */
----------Rule 6 implementation Goes here


/*
 Business Rule 7: A Challenge Must Have an End Date Later Than Its Start DAte
 */
----------Rule 7 implementation Goes here

/*
 Business Rule 8: Deleting a User Must Anonymize Their Recipes Rather than Delete Them
 */
DROP TRIGGER IF EXISTS ANONYMIZE_USER_BEFORE_DELETE_TRIG $$

CREATE TRIGGER ANONYMIZE_USER_BEFORE_DELETE_TRIG
    BEFORE DELETE ON users
    FOR EACH ROW
    BEGIN
        -- Deactivates all login sessions belonging to user to prevent creating orphans.
        UPDATE logins
        SET is_active = 0
        WHERE user_id = OLD.user_id AND is_active = 1;

        -- Removes all notifications for user
        DELETE FROM notifications
        WHERE user_id = OLD.user_id;


/*
 Business Rule 9: Monthly Cooking Summary Must Be Computable from CookLog Data
 */
----------Rule 9 implementation Goes here


/*
 Business Rule 10: Cook-Based Achievement Eligibility Integrity
 */
----------Rule 10 implementation Goes here


/*
 Business Rule 11: Blocked Relationship Interaction Integrity
 */
-- Block check on Likes
DROP TRIGGER IF EXISTS CHECK_BLOCK_BEFORE_LIKE_TRIG $$

CREATE TRIGGER CHECK_BLOCK_BEFORE_LIKE_TRIG
    BEFORE INSERT ON likes
    FOR EACH ROW
    BEGIN
        DECLARE recipe_owner_id INT UNSIGNED DEFAULT NULL;
        DECLARE block_exists BOOLEAN DEFAULT FALSE;

        -- Identifies the user who owns the recipe being liked
        SELECT user_id
        INTO recipe_owner_id
        FROM recipes
        WHERE recipe_id = NEW.recipe_id;

        -- Checks for block in either direction
        SELECT EXISTS (
            SELECT 1
            FROM blocks
            WHERE (requestor_id = NEW.use_id AND target_id = recipe_owner_id)
                OR (requestor_id = recipe_owner_id AND target_id = NEW.use_id)
        ) INTO block_exists;

        IF block_exists THEN
            SIGNAL SQLSTATE '45000'
            SET MESSAGE_TEXT = 'Interaction not allowed: A block exists between users';
        END IF;
END $$

-- Block check on Comments
DROP TRIGGER IF EXISTS CHECK_BLOCK_BEFORE_COMMENT_TRIG $$

CREATE TRIGGER CHECK_BLOCK_BEFORE_COMMENT_TRIG
    BEFORE INSERT ON comments
    FOR EACH ROW
    BEGIN
        DECLARE recipe_owner_id INT UNSIGNED DEFAULT NULL;
        DECLARE block_exists BOOLEAN DEFAULT FALSE;

        -- Identifies the user who owns the recipe being commented on
        SELECT user_id
        INTO recipe_owner_id
        FROM recipes
        WHERE recipe_id = NEW.recipe_id;

        -- Checks for block in either direction
        SELECT EXISTS(
            SELECT 1
            FROM blocks
            WHERE (requestor_id = NEW.use_id AND target_id = recipe_owner_id)
                OR (requestor_id = recipe_owner_id AND target_id = NEW.use_id)
        ) INTO block_exists;

        IF block_exists THEN
            SIGNAL SQLSTATE '45000'
            SET MESSAGE_TEXT = 'Interaction not allowed: A block exists between users';
        END IF;
END $$

-- Block check on Votes
DROP TRIGGER IF EXISTS CHECK_BLOCK_BEFORE_VOTES_TRIG $$

CREATE TRIGGER CHECK_BLOCK_BEFORE_VOTES_TRIG
    BEFORE INSERT ON votes
    FOR EACH ROW
    BEGIN
        DECLARE voter_user_id INT UNSIGNED DEFAULT NULL;
        DECLARE submisison_owner_user_id INT UNSIGNED DEFAULT NULL;
        DECLARE block_exists BOOLEAN DEFAULT FALSE;

        -- Finds the user_id of the voter from the participants table
        SELECT user_id
        INTO voter_user_id
        FROM participants
        WHERE participant_id = NEW.participant_id;

        -- Finds the user_id who owns the submission being voted on
        SELECT p.user_id
        INTO subission_owner_user_id
        FROM submissions s
        WHERE s.submission_id = NEW.submission_id;

        -- Checks for block in either direction
        SELECT EXISTS (
            SELECT 1
            FROM blocks
            WHERE (requestor_id = voter_user_id AND target_id = submission_owner_user_id)
                OR (requestor_id = submission_owner_user_id AND target_id = voter_user_id)
        ) INTO block_exists;

        IF block_exists THEN
            SIGNAL SQLSTATE '45000'
            SET MESSAGE_TEXT = 'Interaction not allowed: A block exists between users.';
        END IF;
END $$


/*
 Business Rule 12: Recipe Ownership Integrity
 */
-- Ownership Check on UPDATE
DROP TRIGGER IF EXISTS CHECK_RECIPE_OWNERSHIP_BEFORE_UPDATING_TRIG $$

CREATE TRIGGER CHECK_RECIPE_OWNERSHIP_BEFORE_UPDATING_TRIG
    BEFORE UPDATE ON recipes
    FOR EACH ROW
    BEGIN
        --OLD.user_id is the original owner in database
        -- @acting_user_id is used before the UPDATE to identify who's attempting the change.
        IF @acting_user_id IS NULL or @acting_user_id != OLD.user_id THEN
            SIGNAL SQLSTATE '45000'
            SET MESSAGE_TEXT = 'Permission denied: Only the owner can modify this recipe.';
        END IF;
END $$

-- Ownership check on DELETE
DROP TRIGGER IF EXISTS CHECK_RECIPE_OWNERSHIP_BEFORE_DELETE_TRIG $$

CREATE TRIGGER CHECK_RECIPE_OWNERSHIP_BEFORE_DELETE_TRIG
    BEFORE UPDATE ON recipes
    FOR EACH ROW
    BEGIN
        --OLD.user_id is the original owner in database
        -- @acting_user_id is used before the DELETE to identify who's attempting the change.
        IF @acting_user_id IS NULL or @acting_user_id != OLD.user_id THEN
            SIGNAL SQLSTATE '45000'
            SET MESSAGE_TEXT = 'Permission denied: Only the owner can delete this recipe.';
        END IF;
END $$


/*
 Business Rule 13: Score Calculation Integrity
 */
----------Rule 13 implementation Goes here


/*
 Business Rule 14: Submission Ownership and Consistency Integrity
 */
----------Rule 14 implementation Goes here


/*
 Business Rule 15: Automatically Award Predefined Achievements
 */
----------Rule 15 implementation Goes here


DELIMETER;