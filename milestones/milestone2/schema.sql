-- MySQL Workbench Forward Engineering

SET @OLD_UNIQUE_CHECKS=@@UNIQUE_CHECKS, UNIQUE_CHECKS=0;
SET @OLD_FOREIGN_KEY_CHECKS=@@FOREIGN_KEY_CHECKS, FOREIGN_KEY_CHECKS=0;
SET @OLD_SQL_MODE=@@SQL_MODE, SQL_MODE='ONLY_FULL_GROUP_BY,STRICT_TRANS_TABLES,NO_ZERO_IN_DATE,NO_ZERO_DATE,ERROR_FOR_DIVISION_BY_ZERO,NO_ENGINE_SUBSTITUTION';

-- -----------------------------------------------------
-- Schema mydb
-- -----------------------------------------------------

-- -----------------------------------------------------
-- Schema mydb
-- -----------------------------------------------------
CREATE SCHEMA IF NOT EXISTS `mydb` DEFAULT CHARACTER SET utf8mb3 ;
SHOW WARNINGS;
USE `mydb` ;

-- -----------------------------------------------------
-- Table `mydb`.`users`
-- -----------------------------------------------------
CREATE TABLE IF NOT EXISTS `mydb`.`users` (
  `user_id` INT UNSIGNED NOT NULL,
  `username` VARCHAR(45) NULL DEFAULT NULL,
  `email` VARCHAR(100) NULL DEFAULT NULL,
  `password` VARCHAR(255) NULL DEFAULT NULL,
  `profile_image_url` VARCHAR(255) NULL DEFAULT NULL,
  `display_name` VARCHAR(35) NULL DEFAULT NULL,
  `first_name` VARCHAR(45) NULL DEFAULT NULL,
  `last_name` VARCHAR(45) NULL DEFAULT NULL,
  `created_at` DATETIME NULL DEFAULT NULL,
  PRIMARY KEY (`user_id`),
  UNIQUE INDEX `email_UNIQUE` (`email` ASC) VISIBLE,
  UNIQUE INDEX `username_UNIQUE` (`username` ASC) VISIBLE)
ENGINE = InnoDB
DEFAULT CHARACTER SET = utf8mb3;

SHOW WARNINGS;

-- -----------------------------------------------------
-- Table `mydb`.`accounts`
-- -----------------------------------------------------
CREATE TABLE IF NOT EXISTS `mydb`.`accounts` (
  `account_id` INT UNSIGNED NOT NULL,
  `user_id` INT UNSIGNED NOT NULL,
  `created_at` DATETIME NOT NULL,
  PRIMARY KEY (`account_id`, `user_id`),
  INDEX `fk_account_user_idx` (`user_id` ASC) VISIBLE,
  CONSTRAINT `FK_ACCOUNT_USERID`
    FOREIGN KEY (`user_id`)
    REFERENCES `mydb`.`users` (`user_id`)
    ON DELETE CASCADE)
ENGINE = InnoDB
DEFAULT CHARACTER SET = utf8mb3;

SHOW WARNINGS;

-- -----------------------------------------------------
-- Table `mydb`.`achievements`
-- -----------------------------------------------------
CREATE TABLE IF NOT EXISTS `mydb`.`achievements` (
  `achievement_id` INT UNSIGNED NOT NULL,
  `code` VARCHAR(100) NOT NULL,
  `name` VARCHAR(100) NOT NULL,
  `description` VARCHAR(500) NULL DEFAULT NULL,
  `points` INT NOT NULL DEFAULT '0',
  PRIMARY KEY (`achievement_id`),
  UNIQUE INDEX `code_UNIQUE` (`code` ASC) VISIBLE)
ENGINE = InnoDB
DEFAULT CHARACTER SET = utf8mb3;

SHOW WARNINGS;

-- -----------------------------------------------------
-- Table `mydb`.`actions`
-- -----------------------------------------------------
CREATE TABLE IF NOT EXISTS `mydb`.`actions` (
  `action_id` INT UNSIGNED NOT NULL,
  `code` VARCHAR(100) NOT NULL,
  `description` VARCHAR(255) NULL DEFAULT NULL,
  `created_at` DATETIME NOT NULL,
  PRIMARY KEY (`action_id`),
  UNIQUE INDEX `code_UNIQUE` (`code` ASC) VISIBLE)
ENGINE = InnoDB
DEFAULT CHARACTER SET = utf8mb3;

SHOW WARNINGS;

-- -----------------------------------------------------
-- Table `mydb`.`admin`
-- -----------------------------------------------------
CREATE TABLE IF NOT EXISTS `mydb`.`admin` (
  `user_id` INT UNSIGNED NOT NULL,
  `granted_at` DATETIME NULL DEFAULT NULL,
  `granted_by` INT UNSIGNED NULL DEFAULT NULL,
  PRIMARY KEY (`user_id`),
  INDEX `fk_admin_granted_by_idx` (`granted_by` ASC) VISIBLE,
  CONSTRAINT `FK_ADMIN_GRANTED_BY`
    FOREIGN KEY (`granted_by`)
    REFERENCES `mydb`.`users` (`user_id`)
    ON DELETE SET NULL
    ON UPDATE CASCADE,
  CONSTRAINT `PKFK_ADMIN_USERID`
    FOREIGN KEY (`user_id`)
    REFERENCES `mydb`.`users` (`user_id`)
    ON DELETE CASCADE
    ON UPDATE CASCADE)
ENGINE = InnoDB
DEFAULT CHARACTER SET = utf8mb3;

SHOW WARNINGS;

-- -----------------------------------------------------
-- Table `mydb`.`allergens`
-- -----------------------------------------------------
CREATE TABLE IF NOT EXISTS `mydb`.`allergens` (
  `allergen_id` INT UNSIGNED NOT NULL,
  `name` VARCHAR(100) NOT NULL,
  `severity` VARCHAR(45) NULL DEFAULT NULL,
  PRIMARY KEY (`allergen_id`),
  UNIQUE INDEX `name_UNIQUE` (`name` ASC) VISIBLE)
ENGINE = InnoDB
DEFAULT CHARACTER SET = utf8mb3;

SHOW WARNINGS;

-- -----------------------------------------------------
-- Table `mydb`.`ingredients`
-- -----------------------------------------------------
CREATE TABLE IF NOT EXISTS `mydb`.`ingredients` (
  `ingredient_id` INT UNSIGNED NOT NULL,
  `name` VARCHAR(100) NOT NULL,
  `canonical_unit` VARCHAR(45) NULL DEFAULT NULL,
  PRIMARY KEY (`ingredient_id`),
  UNIQUE INDEX `name_UNIQUE` (`name` ASC) VISIBLE)
ENGINE = InnoDB
DEFAULT CHARACTER SET = utf8mb3;

SHOW WARNINGS;

-- -----------------------------------------------------
-- Table `mydb`.`allergencomponents`
-- -----------------------------------------------------
CREATE TABLE IF NOT EXISTS `mydb`.`allergencomponents` (
  `ingredient_id` INT UNSIGNED NOT NULL,
  `allergen_id` INT UNSIGNED NOT NULL,
  `notes` VARCHAR(255) NULL DEFAULT NULL,
  PRIMARY KEY (`ingredient_id`, `allergen_id`),
  INDEX `fk_allergen_component_allergen_idx` (`allergen_id` ASC) VISIBLE,
  CONSTRAINT `FK_ALLERGEN_COMPONENT_ALLERGEN`
    FOREIGN KEY (`allergen_id`)
    REFERENCES `mydb`.`allergens` (`allergen_id`)
    ON DELETE CASCADE
    ON UPDATE CASCADE,
  CONSTRAINT `FK_ALLERGEN_COMPONENT_INGREDIENT`
    FOREIGN KEY (`ingredient_id`)
    REFERENCES `mydb`.`ingredients` (`ingredient_id`)
    ON DELETE CASCADE
    ON UPDATE CASCADE)
ENGINE = InnoDB
DEFAULT CHARACTER SET = utf8mb3;

SHOW WARNINGS;

-- -----------------------------------------------------
-- Table `mydb`.`auditlog`
-- -----------------------------------------------------
CREATE TABLE IF NOT EXISTS `mydb`.`auditlog` (
  `audit_id` INT UNSIGNED NOT NULL,
  `user_id` INT UNSIGNED NULL DEFAULT NULL,
  `action_id` INT UNSIGNED NULL DEFAULT NULL,
  `event_type` VARCHAR(100) NOT NULL,
  `payload` JSON NULL DEFAULT NULL,
  `ip_address` VARCHAR(45) NULL DEFAULT NULL,
  `created_at` DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP,
  PRIMARY KEY (`audit_id`),
  INDEX `fk_auditlog_user_idx` (`user_id` ASC) VISIBLE,
  INDEX `fk_auditlog_action_idx` (`action_id` ASC) VISIBLE,
  CONSTRAINT `FK_AUDITLOG_ACTIONID`
    FOREIGN KEY (`action_id`)
    REFERENCES `mydb`.`actions` (`action_id`)
    ON DELETE SET NULL
    ON UPDATE CASCADE,
  CONSTRAINT `FK_AUDITLOG_USERID`
    FOREIGN KEY (`user_id`)
    REFERENCES `mydb`.`users` (`user_id`)
    ON DELETE SET NULL
    ON UPDATE CASCADE)
ENGINE = InnoDB
DEFAULT CHARACTER SET = utf8mb3;

SHOW WARNINGS;

-- -----------------------------------------------------
-- Table `mydb`.`auditlogs`
-- -----------------------------------------------------
CREATE TABLE IF NOT EXISTS `mydb`.`auditlogs` (
  `audit_id` INT UNSIGNED NOT NULL,
  `user_id` INT UNSIGNED NOT NULL,
  `action_id` INT UNSIGNED NOT NULL,
  `event_type` VARCHAR(100) NOT NULL,
  `payload` JSON NULL DEFAULT NULL,
  `ip_address` VARCHAR(45) NULL DEFAULT NULL,
  `created_at` DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP,
  PRIMARY KEY (`audit_id`, `user_id`, `action_id`),
  INDEX `fk_auditlog_user_idx` (`user_id` ASC) VISIBLE,
  INDEX `fk_auditlog_action_idx` (`action_id` ASC) VISIBLE,
  CONSTRAINT `PKFK_AUDITLOG_ACTIONID`
    FOREIGN KEY (`action_id`)
    REFERENCES `mydb`.`actions` (`action_id`)
    ON UPDATE CASCADE,
  CONSTRAINT `PKFK_AUDITLOG_USERID`
    FOREIGN KEY (`user_id`)
    REFERENCES `mydb`.`users` (`user_id`)
    ON UPDATE CASCADE)
ENGINE = InnoDB
DEFAULT CHARACTER SET = utf8mb3;

SHOW WARNINGS;

-- -----------------------------------------------------
-- Table `mydb`.`blocks`
-- -----------------------------------------------------
CREATE TABLE IF NOT EXISTS `mydb`.`blocks` (
  `requester_id` INT UNSIGNED NOT NULL,
  `target_id` INT UNSIGNED NOT NULL,
  `created_at` DATETIME NOT NULL,
  PRIMARY KEY (`requester_id`, `target_id`),
  INDEX `fk_block_target_idx` (`target_id` ASC) VISIBLE,
  CONSTRAINT `PKFK_BLOCK_REQUESTERID`
    FOREIGN KEY (`requester_id`)
    REFERENCES `mydb`.`users` (`user_id`)
    ON DELETE CASCADE,
  CONSTRAINT `PKFK_BLOCK_TARGETID`
    FOREIGN KEY (`target_id`)
    REFERENCES `mydb`.`users` (`user_id`)
    ON DELETE CASCADE)
ENGINE = InnoDB
DEFAULT CHARACTER SET = utf8mb3;

SHOW WARNINGS;

-- -----------------------------------------------------
-- Table `mydb`.`scoringrules`
-- -----------------------------------------------------
CREATE TABLE IF NOT EXISTS `mydb`.`scoringrules` (
  `scoring_rule_id` INT UNSIGNED NOT NULL,
  `action_name` VARCHAR(100) NOT NULL,
  `game_type` VARCHAR(100) NOT NULL,
  `points` INT NOT NULL DEFAULT '0',
  `description` VARCHAR(255) NULL DEFAULT NULL,
  `created_at` DATETIME NOT NULL,
  PRIMARY KEY (`scoring_rule_id`),
  UNIQUE INDEX `uq_scoring_rule` (`action_name` ASC, `game_type` ASC) VISIBLE)
ENGINE = InnoDB
DEFAULT CHARACTER SET = utf8mb3;

SHOW WARNINGS;

-- -----------------------------------------------------
-- Table `mydb`.`cuisines`
-- -----------------------------------------------------
CREATE TABLE IF NOT EXISTS `mydb`.`cuisines` (
  `cuisine_id` INT UNSIGNED NOT NULL AUTO_INCREMENT,
  `name` VARCHAR(100) NOT NULL,
  `description` VARCHAR(255) NULL DEFAULT NULL,
  `region` VARCHAR(100) NULL DEFAULT NULL,
  PRIMARY KEY (`cuisine_id`),
  UNIQUE INDEX `name_UNIQUE` (`name` ASC) VISIBLE)
ENGINE = InnoDB
DEFAULT CHARACTER SET = utf8mb3;

SHOW WARNINGS;

-- -----------------------------------------------------
-- Table `mydb`.`diets`
-- -----------------------------------------------------
CREATE TABLE IF NOT EXISTS `mydb`.`diets` (
  `diet_id` INT UNSIGNED NOT NULL AUTO_INCREMENT,
  `name` VARCHAR(100) NOT NULL,
  `description` VARCHAR(255) NULL DEFAULT NULL,
  `restrictions` VARCHAR(255) NOT NULL,
  PRIMARY KEY (`diet_id`),
  UNIQUE INDEX `name_UNIQUE` (`name` ASC) VISIBLE)
ENGINE = InnoDB
DEFAULT CHARACTER SET = utf8mb3;

SHOW WARNINGS;

-- -----------------------------------------------------
-- Table `mydb`.`courses`
-- -----------------------------------------------------
CREATE TABLE IF NOT EXISTS `mydb`.`courses` (
  `course_id` INT UNSIGNED NOT NULL AUTO_INCREMENT,
  `name` VARCHAR(100) NOT NULL,
  `description` VARCHAR(255) NULL DEFAULT NULL,
  `typical_order` INT NULL DEFAULT NULL,
  PRIMARY KEY (`course_id`),
  UNIQUE INDEX `name_UNIQUE` (`name` ASC) VISIBLE)
ENGINE = InnoDB
DEFAULT CHARACTER SET = utf8mb3;

SHOW WARNINGS;

-- -----------------------------------------------------
-- Table `mydb`.`recipes`
-- -----------------------------------------------------
CREATE TABLE IF NOT EXISTS `mydb`.`recipes` (
  `recipe_id` INT UNSIGNED NOT NULL,
  `user_id` INT UNSIGNED NULL DEFAULT NULL,
  `title` VARCHAR(200) NULL DEFAULT NULL,
  `description` VARCHAR(1000) NULL DEFAULT NULL,
  `prep_time_minutes` INT NULL DEFAULT NULL,
  `cook_time_minutes` INT NULL DEFAULT NULL,
  `serves` TINYINT NULL DEFAULT NULL,
  `created_at` DATETIME NULL DEFAULT NULL,
  `cuisine_id` INT UNSIGNED NULL DEFAULT NULL,
  `course_id` INT UNSIGNED NULL DEFAULT NULL,
  `diet_id` INT UNSIGNED NULL DEFAULT NULL,
  PRIMARY KEY (`recipe_id`),
  INDEX `fk_recipe_user_idx` (`user_id` ASC) VISIBLE,
  INDEX `FK_RECIPES_COURSEID_idx` (`course_id` ASC) VISIBLE,
  INDEX `FK_RECIPES_DIETID_idx` (`diet_id` ASC) VISIBLE,
  INDEX `FK_RECIPES_CUISINEID_idx` (`cuisine_id` ASC) VISIBLE,
  CONSTRAINT `FK_RECIPES_CUISINEID`
    FOREIGN KEY (`cuisine_id`)
    REFERENCES `mydb`.`cuisines` (`cuisine_id`)
    ON DELETE SET NULL
    ON UPDATE CASCADE,
  CONSTRAINT `PKFK_RECIPE_USERID`
    FOREIGN KEY (`user_id`)
    REFERENCES `mydb`.`users` (`user_id`)
    ON DELETE SET NULL
    ON UPDATE CASCADE,
  CONSTRAINT `FK_RECIPES_DIETID`
    FOREIGN KEY (`diet_id`)
    REFERENCES `mydb`.`diets` (`diet_id`)
    ON DELETE NO ACTION
    ON UPDATE NO ACTION,
  CONSTRAINT `FK_RECIPES_COURSEID`
    FOREIGN KEY (`course_id`)
    REFERENCES `mydb`.`courses` (`course_id`)
    ON DELETE NO ACTION
    ON UPDATE NO ACTION)
ENGINE = InnoDB
DEFAULT CHARACTER SET = utf8mb3;

SHOW WARNINGS;

-- -----------------------------------------------------
-- Table `mydb`.`games`
-- -----------------------------------------------------
CREATE TABLE IF NOT EXISTS `mydb`.`games` (
  `game_id` INT UNSIGNED NOT NULL,
  `recipe_id` INT UNSIGNED NULL DEFAULT NULL,
  `name` VARCHAR(100) NULL DEFAULT NULL,
  `type` VARCHAR(45) NULL DEFAULT NULL,
  `start_at` DATETIME NULL DEFAULT NULL,
  `end_at` DATETIME NULL DEFAULT NULL,
  `created_at` DATETIME NULL DEFAULT NULL,
  PRIMARY KEY (`game_id`),
  INDEX `fk_game_recipe_idx` (`recipe_id` ASC) VISIBLE,
  CONSTRAINT `FK_GAME_RECIPEID`
    FOREIGN KEY (`recipe_id`)
    REFERENCES `mydb`.`recipes` (`recipe_id`)
    ON DELETE SET NULL
    ON UPDATE CASCADE)
ENGINE = InnoDB
DEFAULT CHARACTER SET = utf8mb3;

SHOW WARNINGS;

-- -----------------------------------------------------
-- Table `mydb`.`challenges`
-- -----------------------------------------------------
CREATE TABLE IF NOT EXISTS `mydb`.`challenges` (
  `game_id` INT UNSIGNED NOT NULL,
  `begin_at` DATETIME NULL DEFAULT NULL,
  `end_at` DATETIME NULL DEFAULT NULL,
  `target_condition` VARCHAR(100) NULL DEFAULT NULL,
  `target_count` TINYINT NULL DEFAULT NULL,
  `scoring_rule_id` INT UNSIGNED NULL DEFAULT NULL,
  PRIMARY KEY (`game_id`),
  INDEX `fk_challenge_scoring_rule_idx` (`scoring_rule_id` ASC) VISIBLE,
  CONSTRAINT `FK_CHALLENGE_SCORINGRULEID`
    FOREIGN KEY (`scoring_rule_id`)
    REFERENCES `mydb`.`scoringrules` (`scoring_rule_id`)
    ON DELETE SET NULL
    ON UPDATE CASCADE,
  CONSTRAINT `PKFK_CHALLENGES_GAMEID`
    FOREIGN KEY (`game_id`)
    REFERENCES `mydb`.`games` (`game_id`)
    ON DELETE CASCADE
    ON UPDATE CASCADE)
ENGINE = InnoDB
DEFAULT CHARACTER SET = utf8mb3;

SHOW WARNINGS;

-- -----------------------------------------------------
-- Table `mydb`.`collections`
-- -----------------------------------------------------
CREATE TABLE IF NOT EXISTS `mydb`.`collections` (
  `collection_id` INT UNSIGNED NOT NULL,
  `account_id` INT UNSIGNED NOT NULL,
  `name` VARCHAR(100) NOT NULL,
  `description` VARCHAR(500) NULL DEFAULT NULL,
  `created_at` DATETIME NOT NULL,
  PRIMARY KEY (`collection_id`),
  INDEX `fk_collection_account_idx` (`account_id` ASC) VISIBLE,
  CONSTRAINT `FK_COLLECTION_ACCOUNTID`
    FOREIGN KEY (`account_id`)
    REFERENCES `mydb`.`users` (`user_id`)
    ON DELETE CASCADE
    ON UPDATE CASCADE)
ENGINE = InnoDB
DEFAULT CHARACTER SET = utf8mb3;

SHOW WARNINGS;

-- -----------------------------------------------------
-- Table `mydb`.`collectedrecipes`
-- -----------------------------------------------------
CREATE TABLE IF NOT EXISTS `mydb`.`collectedrecipes` (
  `collection_id` INT UNSIGNED NOT NULL,
  `recipe_id` INT UNSIGNED NOT NULL,
  `added_at` DATETIME NOT NULL,
  PRIMARY KEY (`collection_id`, `recipe_id`),
  INDEX `fk_collected_recipe_idx` (`recipe_id` ASC) VISIBLE,
  CONSTRAINT `FK_COLLECTED_COLLECTIONID`
    FOREIGN KEY (`collection_id`)
    REFERENCES `mydb`.`collections` (`collection_id`)
    ON DELETE CASCADE
    ON UPDATE CASCADE,
  CONSTRAINT `FK_COLLECTED_RECIPEID`
    FOREIGN KEY (`recipe_id`)
    REFERENCES `mydb`.`recipes` (`recipe_id`)
    ON DELETE CASCADE
    ON UPDATE CASCADE)
ENGINE = InnoDB
DEFAULT CHARACTER SET = utf8mb3;

SHOW WARNINGS;

-- -----------------------------------------------------
-- Table `mydb`.`comments`
-- -----------------------------------------------------
CREATE TABLE IF NOT EXISTS `mydb`.`comments` (
  `comment_id` INT UNSIGNED NOT NULL,
  `parent_comment_id` INT UNSIGNED NULL DEFAULT NULL,
  `recipe_id` INT UNSIGNED NOT NULL,
  `user_id` INT UNSIGNED NOT NULL,
  `content` VARCHAR(300) NULL DEFAULT NULL,
  `created_at` DATETIME NULL DEFAULT NULL,
  PRIMARY KEY (`comment_id`),
  INDEX `fk_comment_parent_idx` (`parent_comment_id` ASC) VISIBLE,
  INDEX `fk_comment_recipe_idx` (`recipe_id` ASC) VISIBLE,
  INDEX `fk_comment_user_idx` (`user_id` ASC) VISIBLE,
  CONSTRAINT `PKFK_COMMENTS_PARENTID`
    FOREIGN KEY (`parent_comment_id`)
    REFERENCES `mydb`.`comments` (`comment_id`)
    ON DELETE CASCADE
    ON UPDATE CASCADE,
  CONSTRAINT `PKFK_COMMENTS_RECIPEID`
    FOREIGN KEY (`recipe_id`)
    REFERENCES `mydb`.`recipes` (`recipe_id`)
    ON DELETE CASCADE
    ON UPDATE CASCADE,
  CONSTRAINT `PKFK_COMMENTS_USERID`
    FOREIGN KEY (`user_id`)
    REFERENCES `mydb`.`users` (`user_id`)
    ON DELETE CASCADE
    ON UPDATE CASCADE)
ENGINE = InnoDB
DEFAULT CHARACTER SET = utf8mb3;

SHOW WARNINGS;

-- -----------------------------------------------------
-- Table `mydb`.`participants`
-- -----------------------------------------------------
CREATE TABLE IF NOT EXISTS `mydb`.`participants` (
  `participant_id` INT UNSIGNED NOT NULL,
  `game_id` INT UNSIGNED NOT NULL,
  `user_id` INT UNSIGNED NOT NULL,
  `joined_at` DATETIME NULL DEFAULT NULL,
  PRIMARY KEY (`participant_id`),
  UNIQUE INDEX `uq_participant` (`game_id` ASC, `user_id` ASC) VISIBLE,
  INDEX `fk_participant_user_idx` (`user_id` ASC) VISIBLE,
  CONSTRAINT `PKFK_PARTICIPANTS_GAMEID`
    FOREIGN KEY (`game_id`)
    REFERENCES `mydb`.`games` (`game_id`)
    ON DELETE CASCADE
    ON UPDATE CASCADE,
  CONSTRAINT `PKFK_PARTICIPANTS_USERID`
    FOREIGN KEY (`user_id`)
    REFERENCES `mydb`.`users` (`user_id`)
    ON DELETE CASCADE
    ON UPDATE CASCADE)
ENGINE = InnoDB
DEFAULT CHARACTER SET = utf8mb3;

SHOW WARNINGS;

-- -----------------------------------------------------
-- Table `mydb`.`submissions`
-- -----------------------------------------------------
CREATE TABLE IF NOT EXISTS `mydb`.`submissions` (
  `submission_id` INT UNSIGNED NOT NULL,
  `participant_id` INT UNSIGNED NOT NULL,
  `game_id` INT UNSIGNED NOT NULL,
  `multimedia_id` INT UNSIGNED NULL DEFAULT NULL,
  `score` INT NULL DEFAULT '0',
  `created_at` DATETIME NOT NULL,
  PRIMARY KEY (`submission_id`),
  INDEX `fk_submission_participant_idx` (`participant_id` ASC) VISIBLE,
  INDEX `fk_submission_game_idx` (`game_id` ASC) VISIBLE,
  INDEX `fk_submission_multimedia_idx` (`multimedia_id` ASC) VISIBLE,
  CONSTRAINT `FK_SUBMISSION_GAMEID`
    FOREIGN KEY (`game_id`)
    REFERENCES `mydb`.`games` (`game_id`)
    ON DELETE CASCADE
    ON UPDATE CASCADE,
  CONSTRAINT `FK_SUBMISSION_MULTIMEDIAID`
    FOREIGN KEY (`multimedia_id`)
    REFERENCES `mydb`.`multimedia` (`multimedia_id`)
    ON DELETE SET NULL
    ON UPDATE CASCADE,
  CONSTRAINT `FK_SUBMISSION_PARTICIPANTID`
    FOREIGN KEY (`participant_id`)
    REFERENCES `mydb`.`participants` (`participant_id`)
    ON DELETE CASCADE
    ON UPDATE CASCADE)
ENGINE = InnoDB
DEFAULT CHARACTER SET = utf8mb3;

SHOW WARNINGS;

-- -----------------------------------------------------
-- Table `mydb`.`multimedia`
-- -----------------------------------------------------
CREATE TABLE IF NOT EXISTS `mydb`.`multimedia` (
  `multimedia_id` INT UNSIGNED NOT NULL,
  `recipe_id` INT UNSIGNED NULL DEFAULT NULL,
  `submission_id` INT UNSIGNED NULL DEFAULT NULL,
  `cook_log_id` INT UNSIGNED NULL DEFAULT NULL,
  `file_url` VARCHAR(500) NOT NULL,
  `mime_type` VARCHAR(100) NULL DEFAULT NULL,
  `created_at` DATETIME NOT NULL,
  PRIMARY KEY (`multimedia_id`),
  INDEX `fk_multimedia_recipe_idx` (`recipe_id` ASC) VISIBLE,
  INDEX `fk_multimedia_submission_idx` (`submission_id` ASC) VISIBLE,
  INDEX `fk_multimedia_cooklog_idx` (`cook_log_id` ASC) VISIBLE,
  CONSTRAINT `FK_MULTIMEDIA_RECIPEID`
    FOREIGN KEY (`recipe_id`)
    REFERENCES `mydb`.`recipes` (`recipe_id`)
    ON DELETE SET NULL
    ON UPDATE CASCADE,
  CONSTRAINT `FK_MULTIMEDIA_SUBMISSIONID`
    FOREIGN KEY (`submission_id`)
    REFERENCES `mydb`.`submissions` (`submission_id`)
    ON DELETE SET NULL
    ON UPDATE CASCADE)
ENGINE = InnoDB
DEFAULT CHARACTER SET = utf8mb3;

SHOW WARNINGS;

-- -----------------------------------------------------
-- Table `mydb`.`cooklog`
-- -----------------------------------------------------
CREATE TABLE IF NOT EXISTS `mydb`.`cooklog` (
  `account_id` INT UNSIGNED NOT NULL,
  `recipe_id` INT UNSIGNED NOT NULL,
  `multimedia_id` INT UNSIGNED NULL DEFAULT NULL,
  `first_cooked_at` DATETIME NULL DEFAULT NULL,
  `last_cooked_at` DATETIME NULL DEFAULT NULL,
  `cook_count` INT NOT NULL DEFAULT '1',
  PRIMARY KEY (`account_id`, `recipe_id`),
  INDEX `fk_cooklog_recipe_idx` (`recipe_id` ASC) VISIBLE,
  INDEX `fk_cooklog_multimedia_idx` (`multimedia_id` ASC) VISIBLE,
  CONSTRAINT `FK_COOKLOG_ACCOUNTID`
    FOREIGN KEY (`account_id`)
    REFERENCES `mydb`.`users` (`user_id`)
    ON DELETE CASCADE
    ON UPDATE CASCADE,
  CONSTRAINT `FK_COOKLOG_MULTIMEDIAID`
    FOREIGN KEY (`multimedia_id`)
    REFERENCES `mydb`.`multimedia` (`multimedia_id`)
    ON DELETE SET NULL
    ON UPDATE CASCADE,
  CONSTRAINT `FK_COOKLOG_RECIPEID`
    FOREIGN KEY (`recipe_id`)
    REFERENCES `mydb`.`recipes` (`recipe_id`)
    ON DELETE CASCADE
    ON UPDATE CASCADE)
ENGINE = InnoDB
DEFAULT CHARACTER SET = utf8mb3;

SHOW WARNINGS;

-- -----------------------------------------------------
-- Table `mydb`.`cookoffs`
-- -----------------------------------------------------
CREATE TABLE IF NOT EXISTS `mydb`.`cookoffs` (
  `game_id` INT UNSIGNED NOT NULL,
  `rules_text` VARCHAR(1000) NULL DEFAULT NULL,
  `min_submissions` TINYINT NULL DEFAULT NULL,
  PRIMARY KEY (`game_id`),
  CONSTRAINT `PKFK_COOKOFFS_GAMEID`
    FOREIGN KEY (`game_id`)
    REFERENCES `mydb`.`games` (`game_id`)
    ON DELETE CASCADE
    ON UPDATE CASCADE)
ENGINE = InnoDB
DEFAULT CHARACTER SET = utf8mb3;

SHOW WARNINGS;

-- -----------------------------------------------------
-- Table `mydb`.`duels`
-- -----------------------------------------------------
CREATE TABLE IF NOT EXISTS `mydb`.`duels` (
  `game_id` INT UNSIGNED NOT NULL,
  `max_participants` INT NULL DEFAULT NULL,
  PRIMARY KEY (`game_id`),
  CONSTRAINT `PKFK_DUELS_GAMEID`
    FOREIGN KEY (`game_id`)
    REFERENCES `mydb`.`games` (`game_id`)
    ON DELETE CASCADE
    ON UPDATE CASCADE)
ENGINE = InnoDB
DEFAULT CHARACTER SET = utf8mb3;

SHOW WARNINGS;

-- -----------------------------------------------------
-- Table `mydb`.`friendships`
-- -----------------------------------------------------
CREATE TABLE IF NOT EXISTS `mydb`.`friendships` (
  `user_id_a` INT UNSIGNED NOT NULL,
  `user_id_b` INT UNSIGNED NOT NULL,
  `status` VARCHAR(45) NOT NULL,
  `created_at` DATETIME NOT NULL,
  `accepted_at` DATETIME NULL DEFAULT NULL,
  PRIMARY KEY (`user_id_a`, `user_id_b`),
  INDEX `fk_friendship_user_b_idx` (`user_id_b` ASC) VISIBLE,
  CONSTRAINT `PKFK_FRIENDSHIP_USERIDA`
    FOREIGN KEY (`user_id_a`)
    REFERENCES `mydb`.`users` (`user_id`)
    ON DELETE CASCADE,
  CONSTRAINT `PKFK_FRIENDSHIP_USERIDB`
    FOREIGN KEY (`user_id_b`)
    REFERENCES `mydb`.`users` (`user_id`)
    ON DELETE CASCADE)
ENGINE = InnoDB
DEFAULT CHARACTER SET = utf8mb3;

SHOW WARNINGS;

-- -----------------------------------------------------
-- Table `mydb`.`hashtags`
-- -----------------------------------------------------
CREATE TABLE IF NOT EXISTS `mydb`.`hashtags` (
  `hashtag_id` INT UNSIGNED NOT NULL,
  `tag_text` VARCHAR(100) NOT NULL,
  `created_at` DATETIME NOT NULL,
  PRIMARY KEY (`hashtag_id`),
  UNIQUE INDEX `tag_text_UNIQUE` (`tag_text` ASC) VISIBLE)
ENGINE = InnoDB
DEFAULT CHARACTER SET = utf8mb3;

SHOW WARNINGS;

-- -----------------------------------------------------
-- Table `mydb`.`images`
-- -----------------------------------------------------
CREATE TABLE IF NOT EXISTS `mydb`.`images` (
  `multimedia_id` INT UNSIGNED NOT NULL,
  `alt_text` VARCHAR(255) NULL DEFAULT NULL,
  PRIMARY KEY (`multimedia_id`),
  CONSTRAINT `PKFK_IMAGE_MULTIMEDIAID`
    FOREIGN KEY (`multimedia_id`)
    REFERENCES `mydb`.`multimedia` (`multimedia_id`)
    ON DELETE CASCADE
    ON UPDATE CASCADE)
ENGINE = InnoDB
DEFAULT CHARACTER SET = utf8mb3;

SHOW WARNINGS;

-- -----------------------------------------------------
-- Table `mydb`.`pvpgames`
-- -----------------------------------------------------
CREATE TABLE IF NOT EXISTS `mydb`.`pvpgames` (
  `pvp_game_id` INT UNSIGNED NOT NULL,
  `invite_id` INT UNSIGNED NULL DEFAULT NULL,
  `type` VARCHAR(45) NOT NULL,
  `created_at` DATETIME NOT NULL,
  PRIMARY KEY (`pvp_game_id`),
  INDEX `fk_pvpgame_invite_idx` (`invite_id` ASC) VISIBLE,
  CONSTRAINT `FK_PVPGAME_INVITEID`
    FOREIGN KEY (`invite_id`)
    REFERENCES `mydb`.`invites` (`invite_id`)
    ON DELETE SET NULL
    ON UPDATE CASCADE)
ENGINE = InnoDB
DEFAULT CHARACTER SET = utf8mb3;

SHOW WARNINGS;

-- -----------------------------------------------------
-- Table `mydb`.`invites`
-- -----------------------------------------------------
CREATE TABLE IF NOT EXISTS `mydb`.`invites` (
  `invite_id` INT UNSIGNED NOT NULL,
  `sender_id` INT UNSIGNED NOT NULL,
  `receiver_id` INT UNSIGNED NOT NULL,
  `game_id` INT UNSIGNED NULL DEFAULT NULL,
  `status` VARCHAR(45) NOT NULL DEFAULT 'pending',
  `created_at` DATETIME NOT NULL,
  PRIMARY KEY (`invite_id`),
  INDEX `fk_invite_sender_idx` (`sender_id` ASC) VISIBLE,
  INDEX `fk_invite_receiver_idx` (`receiver_id` ASC) VISIBLE,
  INDEX `fk_invite_game_idx` (`game_id` ASC) VISIBLE,
  CONSTRAINT `FK_INVITE_PVPGAMEID`
    FOREIGN KEY (`game_id`)
    REFERENCES `mydb`.`pvpgames` (`pvp_game_id`)
    ON DELETE SET NULL
    ON UPDATE CASCADE,
  CONSTRAINT `FK_INVITE_RECEIVERID`
    FOREIGN KEY (`receiver_id`)
    REFERENCES `mydb`.`users` (`user_id`)
    ON DELETE CASCADE
    ON UPDATE CASCADE,
  CONSTRAINT `FK_INVITE_SENDERID`
    FOREIGN KEY (`sender_id`)
    REFERENCES `mydb`.`users` (`user_id`)
    ON DELETE CASCADE
    ON UPDATE CASCADE)
ENGINE = InnoDB
DEFAULT CHARACTER SET = utf8mb3;

SHOW WARNINGS;

-- -----------------------------------------------------
-- Table `mydb`.`likes`
-- -----------------------------------------------------
CREATE TABLE IF NOT EXISTS `mydb`.`likes` (
  `user_id` INT UNSIGNED NOT NULL,
  `recipe_id` INT UNSIGNED NOT NULL,
  `created_at` DATETIME NOT NULL,
  PRIMARY KEY (`user_id`, `recipe_id`),
  INDEX `fk_likes_recipe_idx` (`recipe_id` ASC) VISIBLE,
  CONSTRAINT `PKFK_LIKES_RECIPEID`
    FOREIGN KEY (`recipe_id`)
    REFERENCES `mydb`.`recipes` (`recipe_id`)
    ON DELETE CASCADE
    ON UPDATE CASCADE,
  CONSTRAINT `PKFK_LIKES_USERID`
    FOREIGN KEY (`user_id`)
    REFERENCES `mydb`.`users` (`user_id`)
    ON DELETE CASCADE
    ON UPDATE CASCADE)
ENGINE = InnoDB
DEFAULT CHARACTER SET = utf8mb3;

SHOW WARNINGS;

-- -----------------------------------------------------
-- Table `mydb`.`logins`
-- -----------------------------------------------------
CREATE TABLE IF NOT EXISTS `mydb`.`logins` (
  `login_id` INT UNSIGNED NOT NULL,
  `user_id` INT UNSIGNED NOT NULL,
  `account_id` INT UNSIGNED NOT NULL,
  `logged_in_at` DATETIME NOT NULL,
  `is_active` TINYINT(1) NULL DEFAULT '1',
  PRIMARY KEY (`login_id`, `user_id`, `account_id`),
  INDEX `fk_login_account_idx` (`account_id` ASC, `user_id` ASC) VISIBLE,
  CONSTRAINT `FK_LOGIN_ACCOUNTID_USERID`
    FOREIGN KEY (`account_id` , `user_id`)
    REFERENCES `mydb`.`accounts` (`account_id` , `user_id`)
    ON DELETE CASCADE)
ENGINE = InnoDB
DEFAULT CHARACTER SET = utf8mb3;

SHOW WARNINGS;

-- -----------------------------------------------------
-- Table `mydb`.`notificationtypes`
-- -----------------------------------------------------
CREATE TABLE IF NOT EXISTS `mydb`.`notificationtypes` (
  `notification_type_id` INT UNSIGNED NOT NULL,
  `type_name` VARCHAR(45) NOT NULL,
  `description` VARCHAR(255) NULL DEFAULT NULL,
  PRIMARY KEY (`notification_type_id`),
  UNIQUE INDEX `type_name_UNIQUE` (`type_name` ASC) VISIBLE)
ENGINE = InnoDB
DEFAULT CHARACTER SET = utf8mb3;

SHOW WARNINGS;

-- -----------------------------------------------------
-- Table `mydb`.`notifications`
-- -----------------------------------------------------
CREATE TABLE IF NOT EXISTS `mydb`.`notifications` (
  `notification_id` INT UNSIGNED NOT NULL,
  `user_id` INT UNSIGNED NOT NULL,
  `notification_type_id` INT UNSIGNED NOT NULL,
  `is_read` TINYINT(1) NOT NULL DEFAULT '0',
  `created_at` DATETIME NOT NULL,
  PRIMARY KEY (`notification_id`),
  INDEX `fk_notif_user_idx` (`user_id` ASC) VISIBLE,
  INDEX `fk_notif_type_idx` (`notification_type_id` ASC) VISIBLE,
  CONSTRAINT `FK_NOTIFICATION_TYPEID`
    FOREIGN KEY (`notification_type_id`)
    REFERENCES `mydb`.`notificationtypes` (`notification_type_id`)
    ON DELETE RESTRICT
    ON UPDATE CASCADE,
  CONSTRAINT `FK_NOTIFICATION_USERID`
    FOREIGN KEY (`user_id`)
    REFERENCES `mydb`.`users` (`user_id`)
    ON DELETE CASCADE
    ON UPDATE CASCADE)
ENGINE = InnoDB
DEFAULT CHARACTER SET = utf8mb3;

SHOW WARNINGS;

-- -----------------------------------------------------
-- Table `mydb`.`recipehashtags`
-- -----------------------------------------------------
CREATE TABLE IF NOT EXISTS `mydb`.`recipehashtags` (
  `recipe_id` INT UNSIGNED NOT NULL,
  `hashtag_id` INT UNSIGNED NOT NULL,
  PRIMARY KEY (`recipe_id`, `hashtag_id`),
  INDEX `fk_recipetag_hashtag_idx` (`hashtag_id` ASC) VISIBLE,
  CONSTRAINT `FK_RECIPETAG_HASHTAGID`
    FOREIGN KEY (`hashtag_id`)
    REFERENCES `mydb`.`hashtags` (`hashtag_id`)
    ON DELETE CASCADE
    ON UPDATE CASCADE,
  CONSTRAINT `FK_RECIPETAG_RECIPEID`
    FOREIGN KEY (`recipe_id`)
    REFERENCES `mydb`.`recipes` (`recipe_id`)
    ON DELETE CASCADE
    ON UPDATE CASCADE)
ENGINE = InnoDB
DEFAULT CHARACTER SET = utf8mb3;

SHOW WARNINGS;

-- -----------------------------------------------------
-- Table `mydb`.`recipeingredients`
-- -----------------------------------------------------
CREATE TABLE IF NOT EXISTS `mydb`.`recipeingredients` (
  `ingredient_id` INT UNSIGNED NOT NULL,
  `recipe_id` INT UNSIGNED NOT NULL,
  `quantity` DECIMAL(10,3) NULL DEFAULT NULL,
  `unit` VARCHAR(45) NULL DEFAULT NULL,
  PRIMARY KEY (`ingredient_id`, `recipe_id`),
  INDEX `fk_recipe_component_recipe_idx` (`recipe_id` ASC) VISIBLE,
  CONSTRAINT `FK_RECIPE_COMPONENT_INGREDIENTS`
    FOREIGN KEY (`ingredient_id`)
    REFERENCES `mydb`.`ingredients` (`ingredient_id`)
    ON DELETE CASCADE
    ON UPDATE CASCADE,
  CONSTRAINT `FK_RECIPE_COMPONENT_RECIPE`
    FOREIGN KEY (`recipe_id`)
    REFERENCES `mydb`.`recipes` (`recipe_id`)
    ON DELETE CASCADE
    ON UPDATE CASCADE)
ENGINE = InnoDB
DEFAULT CHARACTER SET = utf8mb3;

SHOW WARNINGS;

-- -----------------------------------------------------
-- Table `mydb`.`roles`
-- -----------------------------------------------------
CREATE TABLE IF NOT EXISTS `mydb`.`roles` (
  `role_id` INT UNSIGNED NOT NULL,
  `name` VARCHAR(100) NOT NULL,
  `description` VARCHAR(255) NULL DEFAULT NULL,
  `created_at` DATETIME NOT NULL,
  PRIMARY KEY (`role_id`),
  UNIQUE INDEX `name_UNIQUE` (`name` ASC) VISIBLE)
ENGINE = InnoDB
DEFAULT CHARACTER SET = utf8mb3;

SHOW WARNINGS;

-- -----------------------------------------------------
-- Table `mydb`.`rolepermissions`
-- -----------------------------------------------------
CREATE TABLE IF NOT EXISTS `mydb`.`rolepermissions` (
  `role_id` INT UNSIGNED NOT NULL,
  `action_id` INT UNSIGNED NOT NULL,
  `is_enabled` TINYINT(1) NOT NULL DEFAULT '1',
  `created_at` DATETIME NOT NULL,
  PRIMARY KEY (`role_id`, `action_id`),
  INDEX `fk_roleperm_action_idx` (`action_id` ASC) VISIBLE,
  CONSTRAINT `FK_ROLEPERM_ACTIONID`
    FOREIGN KEY (`action_id`)
    REFERENCES `mydb`.`actions` (`action_id`)
    ON DELETE CASCADE
    ON UPDATE CASCADE,
  CONSTRAINT `FK_ROLEPERM_ROLEID`
    FOREIGN KEY (`role_id`)
    REFERENCES `mydb`.`roles` (`role_id`)
    ON DELETE CASCADE
    ON UPDATE CASCADE)
ENGINE = InnoDB
DEFAULT CHARACTER SET = utf8mb3;

SHOW WARNINGS;

-- -----------------------------------------------------
-- Table `mydb`.`userachievements`
-- -----------------------------------------------------
CREATE TABLE IF NOT EXISTS `mydb`.`userachievements` (
  `user_id` INT UNSIGNED NOT NULL,
  `achievement_id` INT UNSIGNED NOT NULL,
  `earned_at` DATETIME NOT NULL,
  PRIMARY KEY (`user_id`, `achievement_id`),
  INDEX `fk_userachievement_achievement_idx` (`achievement_id` ASC) VISIBLE,
  CONSTRAINT `FK_USERACHIEVEMENT_ACHIEVEMENTID`
    FOREIGN KEY (`achievement_id`)
    REFERENCES `mydb`.`achievements` (`achievement_id`)
    ON DELETE CASCADE
    ON UPDATE CASCADE,
  CONSTRAINT `FK_USERACHIEVEMENT_USERID`
    FOREIGN KEY (`user_id`)
    REFERENCES `mydb`.`users` (`user_id`)
    ON DELETE CASCADE
    ON UPDATE CASCADE)
ENGINE = InnoDB
DEFAULT CHARACTER SET = utf8mb3;

SHOW WARNINGS;

-- -----------------------------------------------------
-- Table `mydb`.`userroles`
-- -----------------------------------------------------
CREATE TABLE IF NOT EXISTS `mydb`.`userroles` (
  `user_id` INT UNSIGNED NOT NULL,
  `role_id` INT UNSIGNED NOT NULL,
  `granted_at` DATETIME NOT NULL,
  `granted_by` INT UNSIGNED NULL DEFAULT NULL,
  PRIMARY KEY (`user_id`, `role_id`),
  INDEX `fk_userrole_role_idx` (`role_id` ASC) VISIBLE,
  INDEX `fk_userrole_granted_by_idx` (`granted_by` ASC) VISIBLE,
  CONSTRAINT `FK_USERROLE_GRANTED_BY`
    FOREIGN KEY (`granted_by`)
    REFERENCES `mydb`.`users` (`user_id`)
    ON DELETE SET NULL
    ON UPDATE CASCADE,
  CONSTRAINT `FK_USERROLE_ROLEID`
    FOREIGN KEY (`role_id`)
    REFERENCES `mydb`.`roles` (`role_id`)
    ON DELETE CASCADE
    ON UPDATE CASCADE,
  CONSTRAINT `FK_USERROLE_USERID`
    FOREIGN KEY (`user_id`)
    REFERENCES `mydb`.`users` (`user_id`)
    ON DELETE CASCADE
    ON UPDATE CASCADE)
ENGINE = InnoDB
DEFAULT CHARACTER SET = utf8mb3;

SHOW WARNINGS;

-- -----------------------------------------------------
-- Table `mydb`.`videos`
-- -----------------------------------------------------
CREATE TABLE IF NOT EXISTS `mydb`.`videos` (
  `multimedia_id` INT UNSIGNED NOT NULL,
  `thumbnail_url` VARCHAR(500) NULL DEFAULT NULL,
  PRIMARY KEY (`multimedia_id`),
  CONSTRAINT `PKFK_VIDEO_MULTIMEDIAID`
    FOREIGN KEY (`multimedia_id`)
    REFERENCES `mydb`.`multimedia` (`multimedia_id`)
    ON DELETE CASCADE
    ON UPDATE CASCADE)
ENGINE = InnoDB
DEFAULT CHARACTER SET = utf8mb3;

SHOW WARNINGS;

-- -----------------------------------------------------
-- Table `mydb`.`votes`
-- -----------------------------------------------------
CREATE TABLE IF NOT EXISTS `mydb`.`votes` (
  `participant_id` INT UNSIGNED NOT NULL,
  `submission_id` INT UNSIGNED NOT NULL,
  `value` TINYINT NOT NULL DEFAULT '1',
  `voted_at` DATETIME NOT NULL,
  PRIMARY KEY (`participant_id`, `submission_id`),
  INDEX `fk_vote_submission_idx` (`submission_id` ASC) VISIBLE,
  CONSTRAINT `FK_VOTE_PARTICIPANTID`
    FOREIGN KEY (`participant_id`)
    REFERENCES `mydb`.`participants` (`participant_id`)
    ON DELETE CASCADE
    ON UPDATE CASCADE,
  CONSTRAINT `FK_VOTE_SUBMISSIONID`
    FOREIGN KEY (`submission_id`)
    REFERENCES `mydb`.`submissions` (`submission_id`)
    ON DELETE CASCADE
    ON UPDATE CASCADE)
ENGINE = InnoDB
DEFAULT CHARACTER SET = utf8mb3;

SHOW WARNINGS;

SET SQL_MODE=@OLD_SQL_MODE;
SET FOREIGN_KEY_CHECKS=@OLD_FOREIGN_KEY_CHECKS;
SET UNIQUE_CHECKS=@OLD_UNIQUE_CHECKS;
