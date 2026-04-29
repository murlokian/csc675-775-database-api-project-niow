-- Business Rules for CSC 675/775 Database Project: Food Fight - Team Niow ----------------

USE mydb;

DELIMITER $$

/*
 Business Rule 1: User Relationship Integrity
 */

CREATE FUNCTION sort_friendship_ids(id_a INT, id_b INT)
RETURNS JSON
DETERMINISTIC
BEGIN
    IF id_a < id_b THEN
        RETURN JSON_OBJECT('a', id_a, 'b', id_b);
    ELSE
        RETURN JSON_OBJECT('a', id_b, 'b', id_a);
    END IF;
END$$

CREATE TRIGGER before_insert_friendship
BEFORE INSERT ON Friendship
FOR EACH ROW
BEGIN
    DECLARE sorted JSON;

    -- Reject self-referencing friendship
    IF NEW.user_id_a = NEW.user_id_b THEN
        SIGNAL SQLSTATE '45000'
        SET MESSAGE_TEXT = 'A user cannot form a Friendship with themselves.';
    END IF;

    -- Normalize ID order using helper function
    SET sorted = sort_friendship_ids(NEW.user_id_a, NEW.user_id_b);
    SET NEW.user_id_a = JSON_UNQUOTE(JSON_EXTRACT(sorted, '$.a'));
    SET NEW.user_id_b = JSON_UNQUOTE(JSON_EXTRACT(sorted, '$.b'));
END$$

ALTER TABLE Friendship
ADD CONSTRAINT uq_friendship_pair UNIQUE (user_id_a, user_id_b);

CREATE TRIGGER before_insert_block
BEFORE INSERT ON Block
FOR EACH ROW
BEGIN
    IF NEW.requester_id = NEW.target_id THEN
        SIGNAL SQLSTATE '45000'
        SET MESSAGE_TEXT = 'A user cannot block themselves.';
    END IF;
END$$

/*
 Business Rule 2: Recipe Interaction Integrity
 */

CREATE TRIGGER before_insert_like
BEFORE INSERT ON `Like`
FOR EACH ROW
BEGIN
    DECLARE active_like_count INT;

    SELECT COUNT(*) INTO active_like_count
    FROM `Like`
    WHERE account_id = NEW.account_id
      AND recipe_id  = NEW.recipe_id
      AND removed_at IS NULL;

    IF active_like_count > 0 THEN
        SIGNAL SQLSTATE '45000'
        SET MESSAGE_TEXT = 'An active Like already exists for this account and recipe.';
    END IF;
END$$

 
/*
 Business Rule 3: Game Type Structural Enforcement
 */

CREATE FUNCTION countVotes(p_game_id INT)
RETURNS INT
READS SQL DATA
BEGIN
    DECLARE vote_total INT;

    SELECT COUNT(*) INTO vote_total
    FROM Vote v
    JOIN Submission s ON v.submission_id = s.submission_id
    WHERE s.game_id = p_game_id;

    RETURN vote_total;
END$$

 CREATE TRIGGER before_insert_participant
BEFORE INSERT ON Participant
FOR EACH ROW
BEGIN
    DECLARE participant_count INT;
    DECLARE is_duel INT;

    -- Check if this game is a Duel
    SELECT COUNT(*) INTO is_duel
    FROM Duel
    WHERE game_id = NEW.game_id;

    -- Only apply the cap if it is a Duel
    IF is_duel > 0 THEN
        SELECT COUNT(*) INTO participant_count
        FROM Participant
        WHERE game_id = NEW.game_id;

        IF participant_count >= 2 THEN
            SIGNAL SQLSTATE '45000'
            SET MESSAGE_TEXT = 'A Duel cannot have more than two Participants.';
        END IF;
    END IF;
END$$
 
CREATE TRIGGER before_update_game_cookoff
BEFORE UPDATE ON Game
FOR EACH ROW
BEGIN
    DECLARE is_cookoff INT;
    DECLARE submission_count INT;

    -- Only run this check if end_at is being set for the first time
    IF NEW.end_at IS NOT NULL AND OLD.end_at IS NULL THEN

        -- Check if this game is a CookOff
        SELECT COUNT(*) INTO is_cookoff
        FROM CookOff
        WHERE game_id = NEW.game_id;

        IF is_cookoff > 0 THEN
            SELECT COUNT(*) INTO submission_count
            FROM Submission
            WHERE game_id = NEW.game_id;

            IF submission_count = 0 THEN
                SIGNAL SQLSTATE '45000'
                SET MESSAGE_TEXT = 'A CookOff cannot close and tally votes without at least one Submission.';
            END IF;

            -- Even if there are submissions, block vote tallying if countVotes returns 0
            IF countVotes(NEW.game_id) = 0 THEN
                SIGNAL SQLSTATE '45000'
                SET MESSAGE_TEXT = 'A CookOff cannot tally votes — no votes have been cast yet.';
            END IF;
        END IF;

    END IF;
END$$

---------- Rule 3 implementation Goes here

/*
 Business Rule 4: An Achievement Cannot be Awarded to the Same Account Twice
 */
---------- Rule 4 implementation Goes here


/*
 Business Rule 5: A Participant Cannot Vote on Their Own Submission
 */
---------- Rule 5 implementation Goes here


/*
 Business Rule 6: A Recipe's Ingredient List Cannot Duplicate Ingredients
 */
---------- Rule 6 implementation Goes here


/*
 Business Rule 7: A Challenge Must Have an End Date Later Than Its Start DAte
 */
DROP TRIGGER IF EXISTS CHECK_INSERT_CHALLENGE_DATE $$

-- BEFORE INSERT trigger

CREATE TRIGGER CHECK_INSERT_CHALLENGE_DATE
    BEFORE INSERT ON challenges
    FOR EACH ROW
    BEGIN
    IF NEW.end_at <= NEW.begin_at THEN
        -- force failure by violating NOT NULL constraint
        SET NEW.end_at = NULL;
    END IF;
END $$

-- BEFORE UPDATE trigger
DROP TRIGGER IF EXISTS CHECK_UPDATE_CHALLENGE_DATE $$

CREATE TRIGGER CHECK_UPDATE_CHALLENGE_DATE
    BEFORE UPDATE ON challenges
    FOR EACH ROW
    BEGIN
      IF NEW.end_at <= NEW.begin_at THEN
        -- force failure by violating NOT NULL constraint
        SET NEW.end_at = NULL;
      END IF;
END $$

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
DROP TABLE IF EXISTS MonthlyCookingSummary;

        CREATE TABLE MonthlyCookingSummary(
            account_id INT UNSIGNED NOT NULL,
            summary_month DATE NOT NULL

        )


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
            WHERE (requester_id = NEW.user_id AND target_id = recipe_owner_id)
                OR (requester_id = recipe_owner_id AND target_id = NEW.user_id)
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
            WHERE (requester_id = NEW.user_id AND target_id = recipe_owner_id)
                OR (requester_id = recipe_owner_id AND target_id = NEW.user_id)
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
            WHERE (requester_id = voter_user_id AND target_id = submission_owner_user_id)
                OR (requester_id = submission_owner_user_id AND target_id = voter_user_id)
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
        -- OLD.user_id is the original owner in database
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
        -- OLD.user_id is the original owner in database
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
