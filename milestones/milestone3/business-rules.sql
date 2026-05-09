/*
   Food Fight - Milestone 3
   Business Requirements Implementation
*/
# **NOTE** can currently only run this file once, no conditional drops or adds have been accounted for
#          (file will run if you select "ignore all" as the ALTER statements are the only issue
# if you must run again, you can also delete all tables and rerun schema.sql THEN this file

USE foodfight_db;

DELIMITER $$

/* =====================================================================================
   Business Requirement #1: User Relationship Integrity
   Users cannot create Friendships or Blocks with themselves.
   Friendships are undirected, so (A, B) and (B, A) must be stored in one canonical order only.
===================================================================================== */

DROP FUNCTION IF EXISTS SMALLER_USER_ID_FN $$
CREATE FUNCTION SMALLER_USER_ID_FN(userA INT UNSIGNED, userB INT UNSIGNED)
RETURNS INT UNSIGNED DETERMINISTIC
BEGIN
    RETURN LEAST(userA, userB);
END $$

DROP FUNCTION IF EXISTS LARGER_USER_ID_FN $$
CREATE FUNCTION LARGER_USER_ID_FN(userA INT UNSIGNED, userB INT UNSIGNED)
RETURNS INT UNSIGNED DETERMINISTIC
BEGIN
    RETURN GREATEST(userA, userB);
END $$

DROP TRIGGER IF EXISTS FRIENDSHIP_INTEGRITY_INSERT_TRG $$
CREATE TRIGGER FRIENDSHIP_INTEGRITY_INSERT_TRG
BEFORE INSERT ON Friendships
FOR EACH ROW
BEGIN
    DECLARE tmp_user_a INT UNSIGNED;
    DECLARE tmp_user_b INT UNSIGNED;

    IF NEW.user_id_a = NEW.user_id_b THEN
        -- ** ALL FORCED FAILURES REPLACED WITH SIGNAL 45000 **
        -- force failure through NOT NULL constraint
        -- SET NEW.user_id_a = NULL;

        SIGNAL SQLSTATE '45000'
        SET MESSAGE_TEXT = 'Users cannot create a friendship with themselves.';
    ELSE
        SET tmp_user_a = SMALLER_USER_ID_FN(NEW.user_id_a, NEW.user_id_b);
        SET tmp_user_b = LARGER_USER_ID_FN(NEW.user_id_a, NEW.user_id_b);
        SET NEW.user_id_a = tmp_user_a;
        SET NEW.user_id_b = tmp_user_b;
    END IF;
END $$

DROP TRIGGER IF EXISTS BLOCK_INTEGRITY_INSERT_TRG $$
CREATE TRIGGER BLOCK_INTEGRITY_INSERT_TRG
BEFORE INSERT ON Blocks
FOR EACH ROW
BEGIN
    IF NEW.requester_id = NEW.target_id THEN
        SIGNAL SQLSTATE '45000'
        SET MESSAGE_TEXT = 'Users cannot block themselves.';
    END IF;
END $$

/* =====================================================================================
   Business Requirement #2: Recipe Interaction Integrity
   Only one active Like may exist for the same User and Recipe.
   Removed Likes can be kept historically and should not prevent a future Like.
   A procedure is called if the same User "re-Likes" the Recipe and the corresponding like_id is updated
===================================================================================== */

ALTER TABLE Likes
    ADD COLUMN removed_at DATETIME NULL AFTER created_at $$

DROP TRIGGER IF EXISTS ACTIVE_LIKE_INSERT_TRG $$
CREATE TRIGGER ACTIVE_LIKE_INSERT_TRG
BEFORE INSERT ON Likes
FOR EACH ROW
BEGIN
    DECLARE active_like_exists BOOLEAN DEFAULT FALSE;

    SELECT EXISTS(
        SELECT 1
        FROM Likes
        WHERE user_id = NEW.user_id
          AND recipe_id = NEW.recipe_id
          AND removed_at IS NULL
    ) INTO active_like_exists;

    IF active_like_exists THEN
        SIGNAL SQLSTATE '45000'
        SET MESSAGE_TEXT = 'Only one active like may exist for the same user and recipe.';
    END IF;
END $$

DROP PROCEDURE IF EXISTS LIKE_RECIPE_PRC $$

CREATE PROCEDURE LIKE_RECIPE_PRC(
    userID INT UNSIGNED,
    recipeID INT UNSIGNED
)
BEGIN
    DECLARE removed_like_exists BOOLEAN DEFAULT FALSE;

    SELECT EXISTS(
        SELECT 1
        FROM Likes
        WHERE user_id = userID
          AND recipe_id = recipeID
          AND removed_at IS NOT NULL
    ) INTO removed_like_exists;

    IF removed_like_exists THEN
        UPDATE Likes
        SET removed_at = NULL,
            created_at = CURRENT_TIMESTAMP
        WHERE user_id = userID
          AND recipe_id = recipeID;
    ELSE
        INSERT INTO Likes(user_id, recipe_id, created_at)
        VALUES(userID, recipeID, CURRENT_TIMESTAMP);
    END IF;
END $$

/* =====================================================================================
   Business Requirement #3: Game Type Structural Enforcement
   Duels may not exceed their participant cap
   CookOffs may not be closed and tallied unless they have at least one Submission.
===================================================================================== */

DROP TRIGGER IF EXISTS DUEL_PARTICIPANT_LIMIT_INSERT_TRG $$
CREATE TRIGGER DUEL_PARTICIPANT_LIMIT_INSERT_TRG
BEFORE INSERT ON Participants
FOR EACH ROW
BEGIN
    DECLARE existing_participants INT DEFAULT 0;
    DECLARE duel_limit INT DEFAULT 2;
    DECLARE is_duel BOOLEAN DEFAULT FALSE;

    SELECT EXISTS(
        SELECT 1 FROM Duels WHERE game_id = NEW.game_id
    ) INTO is_duel;

    IF is_duel THEN
        SELECT COALESCE(max_participants, 2)
        INTO duel_limit
        FROM Duels
        WHERE game_id = NEW.game_id;

        SELECT COUNT(*)
        INTO existing_participants
        FROM Participants
        WHERE game_id = NEW.game_id;

        IF existing_participants >= duel_limit THEN
            SIGNAL SQLSTATE '45000'
            SET MESSAGE_TEXT = 'Duel participant limit exceeded (max 2).';
        END IF;
    END IF;
END $$

DROP PROCEDURE IF EXISTS APPLY_GAME_SCORES_PRC $$
CREATE PROCEDURE APPLY_GAME_SCORES_PRC(gameID INT UNSIGNED)
BEGIN
    DECLARE tmp_game_type VARCHAR(100);
    DECLARE vote_points INT DEFAULT 1;

    SELECT type INTO tmp_game_type
    FROM Games
    WHERE game_id = gameID;

    SELECT points
    INTO vote_points
    FROM ScoringRules
    WHERE action_name = 'VOTE'
      AND game_type = tmp_game_type
    LIMIT 1;

    UPDATE Submissions s
    SET s.score = (
        SELECT COALESCE(SUM(v.value), 0) * vote_points
        FROM Votes v
        WHERE v.submission_id = s.submission_id
    )
    WHERE s.game_id = gameID;
END $$

DROP PROCEDURE IF EXISTS COUNT_VOTES_PRC $$
CREATE PROCEDURE COUNT_VOTES_PRC(gameID INT UNSIGNED)
BEGIN
    CALL APPLY_GAME_SCORES_PRC(gameID);
END $$

DROP TRIGGER IF EXISTS COOKOFF_CLOSE_UPDATE_TRG $$
CREATE TRIGGER COOKOFF_CLOSE_UPDATE_TRG
BEFORE UPDATE ON Games
FOR EACH ROW
BEGIN
    DECLARE is_cookoff BOOLEAN DEFAULT FALSE;
    DECLARE submission_count INT DEFAULT 0;

    SELECT EXISTS(
        SELECT 1 FROM CookOffs WHERE game_id = NEW.game_id
    ) INTO is_cookoff;

    IF is_cookoff AND NEW.end_at IS NOT NULL AND NEW.end_at <= CURRENT_TIMESTAMP THEN
        SELECT COUNT(*)
        INTO submission_count
        FROM Submissions
        WHERE game_id = NEW.game_id;

        IF submission_count = 0 THEN
            SIGNAL SQLSTATE '45000'
            SET MESSAGE_TEXT = 'CookOff cannot be closed without at least one submission.';
        ELSE
            CALL COUNT_VOTES_PRC(NEW.game_id);
        END IF;
    END IF;
END $$

/* =====================================================================================
   Business Requirement #4: An Achievement Cannot Be Awarded to the Same Account Twice
   The table already has a primary key on (user_id, achievement_id), adding a
   named UNIQUE constraint makes the rule explicit.
===================================================================================== */

ALTER TABLE UserAchievements
    ADD CONSTRAINT USERACHIEVEMENT_USER_ACHIEVEMENT_UNIQUE UNIQUE (user_id, achievement_id) $$

/* =====================================================================================
   Business Requirement #5: A Participant Cannot Vote on Their Own Submission
===================================================================================== */

DROP TRIGGER IF EXISTS VOTE_SELF_CHECK_INSERT_TRG $$
CREATE TRIGGER VOTE_SELF_CHECK_INSERT_TRG
BEFORE INSERT ON Votes
FOR EACH ROW
BEGIN
    DECLARE submission_owner_id INT UNSIGNED;

    SELECT participant_id
    INTO submission_owner_id
    FROM Submissions
    WHERE submission_id = NEW.submission_id;

    IF submission_owner_id = NEW.participant_id THEN
        SIGNAL SQLSTATE '45000'
        SET MESSAGE_TEXT = 'Participants cannot vote on their own submissions.';
    END IF;
END $$

/* =====================================================================================
   Business Requirement #6: A Recipe's Ingredient List Cannot Contain Duplicate Ingredients
   The table already has a primary key on (ingredient_id, recipe_id, adding a named unique
   constraint makes the rule explicit using the requested order.
===================================================================================== */

ALTER TABLE RecipeIngredients
    ADD CONSTRAINT RECIPEINGREDIENT_RECIPE_INGREDIENT_UNIQUE UNIQUE (recipe_id, ingredient_id) $$

/* =====================================================================================
   Business Requirement #7: A Challenge Must Have an End Date Later Than Its Start Date
===================================================================================== */

ALTER TABLE Challenges
    MODIFY COLUMN begin_at DATETIME NOT NULL,
    MODIFY COLUMN end_at DATETIME NOT NULL,
    ADD CONSTRAINT CHK_CHALLENGE_DATE_RANGE CHECK (end_at > begin_at) $$

DROP TRIGGER IF EXISTS CHALLENGE_DATE_INSERT_TRG $$
CREATE TRIGGER CHALLENGE_DATE_INSERT_TRG
BEFORE INSERT ON Challenges
FOR EACH ROW
BEGIN
    IF NEW.end_at <= NEW.begin_at THEN
        SIGNAL SQLSTATE '45000'
        SET MESSAGE_TEXT = 'Challenge end date must be later than begin date.';
    END IF;
END $$

DROP TRIGGER IF EXISTS CHALLENGE_DATE_UPDATE_TRG $$
CREATE TRIGGER CHALLENGE_DATE_UPDATE_TRG
BEFORE UPDATE ON Challenges
FOR EACH ROW
BEGIN
    IF NEW.end_at <= NEW.begin_at THEN
        SIGNAL SQLSTATE '45000'
        SET MESSAGE_TEXT = 'Challenge end date must be later than begin date.';
    END IF;
END $$

/* =====================================================================================
   Business Requirement #8: Deleting a User Must Anonymize Their Recipes Rather Than Delete Them
   The Recipes FK already uses ON DELETE SET NULL, and the trigger performs related cleanup.
===================================================================================== */

DROP TRIGGER IF EXISTS USER_DELETE_CLEANUP_TRG $$
CREATE TRIGGER USER_DELETE_CLEANUP_TRG
BEFORE DELETE ON Users
FOR EACH ROW
BEGIN
    DELETE FROM Logins
    WHERE user_id = OLD.user_id;

    DELETE FROM Notifications
    WHERE user_id = OLD.user_id;
END $$

/* =====================================================================================
   Business Requirement #9: Monthly Cooking Summary Must Be Computable from CookLog Data
===================================================================================== */

DROP TABLE IF EXISTS MonthlyCookingSummary $$
CREATE TABLE MonthlyCookingSummary (
    account_id INT UNSIGNED NOT NULL,
    summary_year SMALLINT NOT NULL,
    summary_month TINYINT NOT NULL,
    total_cook_count INT NOT NULL DEFAULT 0,
    unique_recipes_count INT NOT NULL DEFAULT 0,
    media_count INT NOT NULL DEFAULT 0,
    created_at TIMESTAMP NOT NULL DEFAULT CURRENT_TIMESTAMP,
    PRIMARY KEY (account_id, summary_year, summary_month),
    CONSTRAINT FK_MONTHLYCOOKINGSUMMARY_ACCOUNTID
        FOREIGN KEY (account_id)
        REFERENCES Users(user_id)
        ON DELETE CASCADE
        ON UPDATE CASCADE
) $$

DROP TRIGGER IF EXISTS COOKLOG_VALIDATION_INSERT_TRG $$
CREATE TRIGGER COOKLOG_VALIDATION_INSERT_TRG
BEFORE INSERT ON CookLogs
FOR EACH ROW
BEGIN
    IF NEW.last_cooked_at IS NULL OR NEW.cook_count <= 0 THEN
        SIGNAL SQLSTATE '45000'
        SET MESSAGE_TEXT = 'CookLog requires a cook date and positive cook count.';
    END IF;
END $$

DROP TRIGGER IF EXISTS COOKLOG_VALIDATION_UPDATE_TRG $$
CREATE TRIGGER COOKLOG_VALIDATION_UPDATE_TRG
BEFORE UPDATE ON CookLogs
FOR EACH ROW
BEGIN
    IF NEW.last_cooked_at IS NULL OR NEW.cook_count <= 0 THEN
        SIGNAL SQLSTATE '45000'
        SET MESSAGE_TEXT = 'CookLog requires a cook date and positive cook count.';
    END IF;
END $$

DROP EVENT IF EXISTS MONTHLY_COOKING_SUMMARY_EVENT $$
CREATE EVENT MONTHLY_COOKING_SUMMARY_EVENT
ON SCHEDULE EVERY 1 MONTH
STARTS '2026-06-01 00:00:00'
COMMENT 'Aggregates previous month CookLog activity by account'
DO
BEGIN
    DECLARE target_start DATE;
    DECLARE target_end DATE;

    SET target_start = DATE_FORMAT(CURRENT_DATE - INTERVAL 1 MONTH, '%Y-%m-01');
    SET target_end = DATE_FORMAT(CURRENT_DATE, '%Y-%m-01');

    INSERT INTO MonthlyCookingSummary (
        account_id,
        summary_year,
        summary_month,
        total_cook_count,
        unique_recipes_count,
        media_count
    )
    SELECT
        account_id,
        YEAR(target_start),
        MONTH(target_start),
        SUM(cook_count),
        COUNT(DISTINCT recipe_id),
        COUNT(multimedia_id)
    FROM CookLogs
    WHERE last_cooked_at >= target_start
      AND last_cooked_at < target_end
    GROUP BY account_id
    ON DUPLICATE KEY UPDATE
        total_cook_count = VALUES(total_cook_count),
        unique_recipes_count = VALUES(unique_recipes_count),
        media_count = VALUES(media_count),
        created_at = CURRENT_TIMESTAMP;
END $$

/* =====================================================================================
   Business Requirement #10: Cook-Based Achievement Eligibility Integrity
   Adds the threshold field needed to validate cook-based Achievements.
===================================================================================== */

ALTER TABLE Achievements
    ADD COLUMN cooklog_threshold INT UNSIGNED NULL AFTER points $$

DROP TRIGGER IF EXISTS USERACHIEVEMENT_COOKLOG_THRESHOLD_INSERT_TRG $$
CREATE TRIGGER USERACHIEVEMENT_COOKLOG_THRESHOLD_INSERT_TRG
BEFORE INSERT ON UserAchievements
FOR EACH ROW
BEGIN
    DECLARE required_cooks INT UNSIGNED DEFAULT NULL;
    DECLARE actual_cooks INT UNSIGNED DEFAULT 0;

    SELECT cooklog_threshold
    INTO required_cooks
    FROM Achievements
    WHERE achievement_id = NEW.achievement_id;

    IF required_cooks IS NOT NULL THEN
        SELECT COALESCE(SUM(cook_count), 0)
        INTO actual_cooks
        FROM CookLogs
        WHERE account_id = NEW.user_id;

        IF actual_cooks < required_cooks THEN
            SIGNAL SQLSTATE '45000'
            SET MESSAGE_TEXT = 'User has not met the CookLog threshold for this achievement.';
        END IF;
    END IF;
END $$

/* =====================================================================================
   Business Requirement #11: Blocked Relationship Interaction Integrity
===================================================================================== */

DROP TRIGGER IF EXISTS BLOCKED_LIKE_INSERT_TRG $$
CREATE TRIGGER BLOCKED_LIKE_INSERT_TRG
BEFORE INSERT ON Likes
FOR EACH ROW
BEGIN
    DECLARE owner_id INT UNSIGNED DEFAULT NULL;
    DECLARE block_exists BOOLEAN DEFAULT FALSE;

    SELECT user_id
    INTO owner_id
    FROM Recipes
    WHERE recipe_id = NEW.recipe_id;

    IF owner_id IS NOT NULL THEN
        SELECT EXISTS(
            SELECT 1
            FROM Blocks
            WHERE (requester_id = NEW.user_id AND target_id = owner_id)
               OR (requester_id = owner_id AND target_id = NEW.user_id)
        ) INTO block_exists;

        IF block_exists THEN
            SIGNAL SQLSTATE '45000'
            SET MESSAGE_TEXT = 'Blocked users cannot like this recipe.';
        END IF;
    END IF;
END $$

DROP TRIGGER IF EXISTS BLOCKED_COMMENT_INSERT_TRG $$
CREATE TRIGGER BLOCKED_COMMENT_INSERT_TRG
BEFORE INSERT ON Comments
FOR EACH ROW
BEGIN
    DECLARE owner_id INT UNSIGNED DEFAULT NULL;
    DECLARE block_exists BOOLEAN DEFAULT FALSE;

    SELECT user_id
    INTO owner_id
    FROM Recipes
    WHERE recipe_id = NEW.recipe_id;

    IF owner_id IS NOT NULL THEN
        SELECT EXISTS(
            SELECT 1
            FROM Blocks
            WHERE (requester_id = NEW.user_id AND target_id = owner_id)
               OR (requester_id = owner_id AND target_id = NEW.user_id)
        ) INTO block_exists;

        IF block_exists THEN
            SIGNAL SQLSTATE '45000'
            SET MESSAGE_TEXT = 'Blocked users cannot comment on this recipe.';
        END IF;
    END IF;
END $$

DROP TRIGGER IF EXISTS BLOCKED_VOTE_INSERT_TRG $$
CREATE TRIGGER BLOCKED_VOTE_INSERT_TRG
BEFORE INSERT ON Votes
FOR EACH ROW
BEGIN
    DECLARE voter_id INT UNSIGNED DEFAULT NULL;
    DECLARE submission_owner_id INT UNSIGNED DEFAULT NULL;
    DECLARE block_exists BOOLEAN DEFAULT FALSE;

    SELECT user_id
    INTO voter_id
    FROM Participants
    WHERE participant_id = NEW.participant_id;

    SELECT p.user_id
    INTO submission_owner_id
    FROM Submissions s
    JOIN Participants p ON p.participant_id = s.participant_id
    WHERE s.submission_id = NEW.submission_id;

    IF voter_id IS NOT NULL AND submission_owner_id IS NOT NULL THEN
        SELECT EXISTS(
            SELECT 1
            FROM Blocks
            WHERE (requester_id = voter_id AND target_id = submission_owner_id)
               OR (requester_id = submission_owner_id AND target_id = voter_id)
        ) INTO block_exists;

        IF block_exists THEN
            SIGNAL SQLSTATE '45000'
            SET MESSAGE_TEXT = 'Blocked users cannot vote on this submission.';
        END IF;
    END IF;
END $$

/* =====================================================================================
   Business Requirement #12: Recipe Ownership Integrity
   The application must set @current_user_id before updating or deleting Recipes.
===================================================================================== */

DROP TRIGGER IF EXISTS RECIPE_OWNER_UPDATE_TRG $$
CREATE TRIGGER RECIPE_OWNER_UPDATE_TRG
BEFORE UPDATE ON Recipes
FOR EACH ROW
BEGIN
    IF @current_user_id IS NULL OR OLD.user_id IS NULL OR @current_user_id <> OLD.user_id THEN
        SIGNAL SQLSTATE '45000'
        SET MESSAGE_TEXT = 'Only the recipe owner may update this recipe.';
    END IF;
END $$

DROP TRIGGER IF EXISTS RECIPE_OWNER_DELETE_TRG $$
CREATE TRIGGER RECIPE_OWNER_DELETE_TRG
BEFORE DELETE ON Recipes
FOR EACH ROW
BEGIN
    IF @current_user_id IS NULL OR OLD.user_id IS NULL OR @current_user_id <> OLD.user_id THEN
        SIGNAL SQLSTATE '45000'
        SET MESSAGE_TEXT = 'Only the recipe owner may delete this recipe.';
    END IF;
END $$

/* =====================================================================================
   Business Requirement #13: Score Calculation Integrity
   Scores are calculated from ScoringRules instead of being entered arbitrarily.
===================================================================================== */

DROP PROCEDURE IF EXISTS CALCULATE_GAME_SCORES_PRC $$
CREATE PROCEDURE CALCULATE_GAME_SCORES_PRC(gameID INT UNSIGNED)
BEGIN
    CALL APPLY_GAME_SCORES_PRC(gameID);
END $$

/* =====================================================================================
   Business Requirement #14: Submission Ownership and Consistency Integrity
===================================================================================== */

DROP TRIGGER IF EXISTS SUBMISSION_GAME_MATCH_INSERT_TRG $$
CREATE TRIGGER SUBMISSION_GAME_MATCH_INSERT_TRG
BEFORE INSERT ON Submissions
FOR EACH ROW
BEGIN
    DECLARE participant_game_id INT UNSIGNED DEFAULT NULL;

    SELECT game_id
    INTO participant_game_id
    FROM Participants
    WHERE participant_id = NEW.participant_id;

    IF participant_game_id <> NEW.game_id THEN
        SIGNAL SQLSTATE '45000'
        SET MESSAGE_TEXT = 'Submission game_id must match the participant game_id.';
    END IF;
END $$

/* =====================================================================================
   Business Requirement #15: Automatically Award Predefined Achievements
   Awards all eligible COOK_10, COOK_20, ... achievements that exist in Achievements.
===================================================================================== */

DROP PROCEDURE IF EXISTS AWARD_COOK_MILESTONE_PRC $$
CREATE PROCEDURE AWARD_COOK_MILESTONE_PRC(userID INT UNSIGNED)
BEGIN
    DECLARE total_cooks INT DEFAULT 0;

    SELECT COALESCE(SUM(cook_count), 0)
    INTO total_cooks
    FROM CookLogs
    WHERE account_id = userID;

    INSERT INTO UserAchievements (user_id, achievement_id, earned_at)
    SELECT userID, a.achievement_id, CURRENT_TIMESTAMP
    FROM Achievements a
    WHERE a.code REGEXP '^COOK_[0-9]+$'
      AND CAST(SUBSTRING(a.code, 6) AS UNSIGNED) <= total_cooks
      AND MOD(CAST(SUBSTRING(a.code, 6) AS UNSIGNED), 10) = 0
      AND NOT EXISTS (
          SELECT 1
          FROM UserAchievements ua
          WHERE ua.user_id = userID
            AND ua.achievement_id = a.achievement_id
      );
END $$

DROP TRIGGER IF EXISTS COOKLOG_MILESTONE_INSERT_TRG $$
CREATE TRIGGER COOKLOG_MILESTONE_INSERT_TRG
AFTER INSERT ON CookLogs
FOR EACH ROW
BEGIN
    CALL AWARD_COOK_MILESTONE_PRC(NEW.account_id);
END $$

DROP TRIGGER IF EXISTS COOKLOG_MILESTONE_UPDATE_TRG $$
CREATE TRIGGER COOKLOG_MILESTONE_UPDATE_TRG
AFTER UPDATE ON CookLogs
FOR EACH ROW
BEGIN
    CALL AWARD_COOK_MILESTONE_PRC(NEW.account_id);
END $$

DELIMITER ;

-- NOTE! event scheduler must be enabled by a user with enough privileges:
-- SET GLOBAL event_scheduler = ON;
