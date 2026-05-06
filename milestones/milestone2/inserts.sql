-- =============================================================
-- inserts.sql
-- Sample data for all entities in foodfight_db
-- Insertion order respects FK dependencies
-- =============================================================

USE `foodfight_db`;

-- -----------------------------------------------------
-- NotificationTypes (no FKs)
-- -----------------------------------------------------
INSERT INTO `foodfight_db`.`NotificationTypes` (`notification_type_id`, `type_name`, `description`) VALUES
(1, 'like',        'Someone liked your recipe'),
(2, 'comment',     'Someone commented on your recipe'),
(3, 'follow',      'Someone followed you'),
(4, 'achievement', 'You earned a new achievement'),
(5, 'game_invite', 'You were invited to a game'),
(6, 'game_result', 'A game you participated in has ended');

-- -----------------------------------------------------
-- HashTags (no FKs)
-- -----------------------------------------------------
INSERT INTO `foodfight_db`.`HashTags` (`hashtag_id`, `tag_text`, `created_at`) VALUES
(1, 'quickmeals',    '2024-01-01 08:00:00'),
(2, 'vegetarian',    '2024-01-01 08:00:00'),
(3, 'mealprep',      '2024-01-02 09:00:00'),
(4, 'dessert',       '2024-01-03 10:00:00'),
(5, 'healthyeating', '2024-01-04 11:00:00'),
(6, 'spicy',         '2024-01-05 12:00:00');

-- -----------------------------------------------------
-- Cuisine (no FKs)
-- -----------------------------------------------------
INSERT INTO `foodfight_db`.`Cuisines` (`cuisine_id`, `name`, `description`, `region`) VALUES
(1, 'Italian',       'Classic Italian cooking rooted in fresh, simple ingredients',        'Southern Europe'),
(2, 'Mexican',       'Bold and vibrant flavors using chilies, corn, and spices',           'North America'),
(3, 'Japanese',      'Precise and delicate cuisine emphasizing umami and seasonality',     'East Asia'),
(4, 'Indian',        'Rich and aromatic dishes built on layered spices and herbs',         'South Asia'),
(5, 'French',        'Refined techniques and sauces at the foundation of Western cooking', 'Western Europe'),
(6, 'Chinese',       'Diverse regional styles unified by wok cooking and bold sauces',    'East Asia'),
(7, 'Mediterranean', 'Heart-healthy dishes using olive oil, legumes, and fresh produce',  'Mediterranean Basin'),
(8, 'American',      'Comfort-driven cuisine influenced by many cultural traditions',      'North America');

-- -----------------------------------------------------
-- Course (no FKs)
-- -----------------------------------------------------
INSERT INTO `foodfight_db`.`Courses` (`course_id`, `name`, `description`, `typical_order`) VALUES
(1, 'Appetizer',   'Small dishes served before the main meal to stimulate appetite',   1),
(2, 'Soup',        'Hot or cold liquid-based dishes typically served early in a meal', 2),
(3, 'Salad',       'Fresh vegetable or grain-based dishes served cold or at room temp', 3),
(4, 'Main Course', 'The primary and most substantial dish of a meal',                  4),
(5, 'Side Dish',   'Accompaniments served alongside the main course',                  5),
(6, 'Dessert',     'Sweet dishes served at the end of a meal',                         6),
(7, 'Beverage',    'Drinks served alongside or between courses',                       7);

-- -----------------------------------------------------
-- Diet (no FKs)
-- -----------------------------------------------------
INSERT INTO `foodfight_db`.`Diets` (`diet_id`, `name`, `description`, `restrictions`) VALUES
(1, 'Vegan',       'Excludes all animal products including dairy and eggs',          'No meat, poultry, seafood, dairy, or eggs'),
(2, 'Vegetarian',  'Excludes meat and seafood but may include dairy and eggs',       'No meat, poultry, or seafood'),
(3, 'Gluten-Free', 'Excludes gluten-containing grains for medical or dietary needs', 'No wheat, barley, rye, or gluten-containing ingredients'),
(4, 'Dairy-Free',  'Excludes all milk-based products',                               'No milk, cheese, butter, cream, or dairy derivatives'),
(5, 'Keto',        'High-fat, low-carb diet designed to induce ketosis',             'No grains, sugar, starchy vegetables, or high-carb foods'),
(6, 'Paleo',       'Based on foods presumed available to early humans',              'No grains, legumes, dairy, refined sugar, or processed foods'),
(7, 'Halal',       'Permissible under Islamic dietary law',                          'No pork, alcohol, or non-Halal slaughtered meat'),
(8, 'Kosher',      'Prepared in accordance with Jewish dietary laws',                'No pork, shellfish, or mixing of meat and dairy');

-- -----------------------------------------------------
-- Ingredients (no FKs)
-- -----------------------------------------------------
INSERT INTO `foodfight_db`.`Ingredients` (`ingredient_id`, `name`, `canonical_unit`) VALUES
(1, 'All-Purpose Flour', 'g'),
(2, 'Eggs',              'whole'),
(3, 'Butter',            'g'),
(4, 'Milk',              'ml'),
(5, 'Olive Oil',         'ml'),
(6, 'Garlic',            'clove'),
(7, 'Tomatoes',          'g'),
(8, 'Chicken Breast',    'g'),
(9, 'Salt',              'tsp'),
(10,'Black Pepper',      'tsp');

-- -----------------------------------------------------
-- Allergens (no FKs)
-- -----------------------------------------------------
INSERT INTO `foodfight_db`.`Allergens` (`allergen_id`, `name`, `severity`) VALUES
(1, 'Gluten',      'High'),
(2, 'Dairy',       'Medium'),
(3, 'Eggs',        'Medium'),
(4, 'Tree Nuts',   'High'),
(5, 'Peanuts',     'High'),
(6, 'Shellfish',   'High'),
(7, 'Soy',         'Low'),
(8, 'Sesame',      'Medium');

-- -----------------------------------------------------
-- Roles (no FKs)
-- -----------------------------------------------------
INSERT INTO `foodfight_db`.`Roles` (`role_id`, `name`, `description`, `created_at`) VALUES
(1, 'admin',     'Full access to all system features and settings',    '2024-01-01 00:00:00'),
(2, 'moderator', 'Can manage content and users but not system config', '2024-01-01 00:00:00'),
(3, 'member',    'Standard registered user with default permissions',  '2024-01-01 00:00:00'),
(4, 'guest',     'Limited read-only access to public content',         '2024-01-01 00:00:00');

-- -----------------------------------------------------
-- Actions (no FKs)
-- -----------------------------------------------------
INSERT INTO `foodfight_db`.`Actions` (`action_id`, `code`, `description`, `created_at`) VALUES
(1, 'recipe.create',  'Create a new recipe',              '2024-01-01 00:00:00'),
(2, 'recipe.delete',  'Delete any recipe',                '2024-01-01 00:00:00'),
(3, 'comment.delete', 'Delete any comment',               '2024-01-01 00:00:00'),
(4, 'user.ban',       'Ban a user from the platform',     '2024-01-01 00:00:00'),
(5, 'game.create',    'Create a new game or challenge',   '2024-01-01 00:00:00'),
(6, 'content.report', 'Report inappropriate content',     '2024-01-01 00:00:00');

-- -----------------------------------------------------
-- ScoringRules (no FKs)
-- -----------------------------------------------------
INSERT INTO `foodfight_db`.`ScoringRules` (`scoring_rule_id`, `action_name`, `game_type`, `points`, `description`, `created_at`) VALUES
(1, 'submit_recipe',  'cookoff',   10, 'Points for submitting a recipe entry',        '2024-01-01 00:00:00'),
(2, 'receive_vote',   'cookoff',    5, 'Points for each vote received on submission', '2024-01-01 00:00:00'),
(3, 'win_round',      'duel',      25, 'Points for winning a duel round',             '2024-01-01 00:00:00'),
(4, 'complete_task',  'challenge', 15, 'Points for completing a challenge task',      '2024-01-01 00:00:00'),
(5, 'early_submit',   'cookoff',    3, 'Bonus points for submitting before deadline', '2024-01-01 00:00:00');

-- -----------------------------------------------------
-- Achievements (no FKs)
-- -----------------------------------------------------
INSERT INTO `foodfight_db`.`Achievements` (`achievement_id`, `code`, `name`, `description`, `points`) VALUES
(1, 'FIRST_RECIPE',    'First Recipe',      'Published your very first recipe',            10),
(2, 'RECIPE_10',       'Prolific Cook',     'Published 10 or more recipes',                50),
(3, 'FIRST_WIN',       'First Victory',     'Won your first game or challenge',            25),
(4, 'SOCIAL_BUTTERFLY','Social Butterfly',  'Made 10 or more friends on the platform',     20),
(5, 'TOP_RATED',       'Top Rated',         'Received 50 or more likes on a single recipe',30),
(6, 'STREAK_7',        'Week Streak',       'Cooked a recipe every day for 7 days',        40);

-- -----------------------------------------------------
-- Users (no FKs to other tables)
-- -----------------------------------------------------
INSERT INTO `foodfight_db`.`Users` (`user_id`, `username`, `email`, `password`, `profile_image_url`, `display_name`, `first_name`, `last_name`, `created_at`) VALUES
(1, 'chefmaria',   'maria@example.com',   'hashed_pw_1', 'https://cdn.example.com/avatars/1.jpg', 'Chef Maria',   'Maria',   'Garcia',   '2024-01-10 09:00:00'),
(2, 'cookerjohn',  'john@example.com',    'hashed_pw_2', 'https://cdn.example.com/avatars/2.jpg', 'Cooker John',  'John',    'Smith',    '2024-01-11 10:00:00'),
(3, 'foodielisa',  'lisa@example.com',    'hashed_pw_3', 'https://cdn.example.com/avatars/3.jpg', 'Foodie Lisa',  'Lisa',    'Chen',     '2024-01-12 11:00:00'),
(4, 'grillmaster', 'grillm@example.com',  'hashed_pw_4', 'https://cdn.example.com/avatars/4.jpg', 'Grill Master', 'David',   'Johnson',  '2024-01-13 12:00:00'),
(5, 'pastrychef',  'pastry@example.com',  'hashed_pw_5', 'https://cdn.example.com/avatars/5.jpg', 'Pastry Chef',  'Sophie',  'Dupont',   '2024-01-14 13:00:00'),
(6, 'admin_user',  'admin@example.com',   'hashed_pw_6', 'https://cdn.example.com/avatars/6.jpg', 'Admin',        'Alex',    'Admin',    '2024-01-01 00:00:00');

-- -----------------------------------------------------
-- Accounts (FK: Users)
-- -----------------------------------------------------
INSERT INTO `foodfight_db`.`Accounts` (`account_id`, `user_id`, `created_at`) VALUES
(1, 1, '2024-01-10 09:01:00'),
(2, 2, '2024-01-11 10:01:00'),
(3, 3, '2024-01-12 11:01:00'),
(4, 4, '2024-01-13 12:01:00'),
(5, 5, '2024-01-14 13:01:00'),
(6, 6, '2024-01-01 00:01:00');

-- -----------------------------------------------------
-- Admins (FK: Users)
-- -----------------------------------------------------
INSERT INTO `foodfight_db`.`Admins` (`user_id`, `granted_at`, `granted_by`) VALUES
(6, '2024-01-01 00:00:00', NULL);

-- -----------------------------------------------------
-- Friendships (FK: Users)
-- -----------------------------------------------------
INSERT INTO `foodfight_db`.`Friendships` (`user_id_a`, `user_id_b`, `status`, `created_at`, `accepted_at`) VALUES
(1, 2, 'accepted', '2024-01-15 10:00:00', '2024-01-15 12:00:00'),
(1, 3, 'accepted', '2024-01-16 10:00:00', '2024-01-16 11:00:00'),
(2, 4, 'accepted', '2024-01-17 10:00:00', '2024-01-17 14:00:00'),
(3, 5, 'pending',  '2024-01-18 10:00:00', NULL),
(4, 5, 'accepted', '2024-01-19 10:00:00', '2024-01-19 15:00:00');

-- -----------------------------------------------------
-- Blocks (FK: Users)
-- -----------------------------------------------------
INSERT INTO `foodfight_db`.`Blocks` (`requester_id`, `target_id`, `created_at`) VALUES
(1, 4, '2024-02-01 10:00:00'),
(3, 6, '2024-02-02 11:00:00');

-- -----------------------------------------------------
-- Logins (FK: Accounts)
-- -----------------------------------------------------
INSERT INTO `foodfight_db`.`Logins` (`login_id`, `user_id`, `account_id`, `logged_in_at`, `is_active`) VALUES
(1, 1, 1, '2024-03-01 08:00:00', 0),
(2, 1, 1, '2024-03-05 09:00:00', 1),
(3, 2, 2, '2024-03-01 10:00:00', 0),
(4, 2, 2, '2024-03-06 11:00:00', 1),
(5, 3, 3, '2024-03-02 12:00:00', 1),
(6, 4, 4, '2024-03-03 13:00:00', 1),
(7, 5, 5, '2024-03-04 14:00:00', 1);

-- -----------------------------------------------------
-- Notifications (FK: Users, NotificationTypes)
-- -----------------------------------------------------
INSERT INTO `foodfight_db`.`Notifications` (`notification_id`, `user_id`, `notification_type_id`, `is_read`, `created_at`) VALUES
(1, 1, 2, 1, '2024-03-05 10:00:00'),
(2, 2, 1, 0, '2024-03-06 11:00:00'),
(3, 3, 3, 0, '2024-03-07 12:00:00'),
(4, 1, 4, 1, '2024-03-08 13:00:00'),
(5, 4, 5, 0, '2024-03-09 14:00:00');

-- -----------------------------------------------------
-- Recipes (FK: Users, Cuisine, Course, Diet)
-- -----------------------------------------------------
INSERT INTO `foodfight_db`.`Recipes` (`recipe_id`, `user_id`, `title`, `description`, `prep_time_minutes`, `cook_time_minutes`, `serves`, `created_at`, `cuisine_id`, `course_id`, `diet_id`) VALUES
(1, 1, 'Spaghetti Carbonara',    'Classic Roman pasta with eggs, cheese, pancetta and pepper',   15, 20, 4, '2024-02-01 10:00:00', 1, 4, NULL),
(2, 2, 'Chicken Tikka Masala',   'Tender chicken in a rich, spiced tomato cream sauce',          20, 40, 4, '2024-02-02 11:00:00', 4, 4, NULL),
(3, 3, 'Vegan Buddha Bowl',      'Wholesome bowl with roasted vegetables, grains and tahini',    15, 25, 2, '2024-02-03 12:00:00', 7, 4, 1),
(4, 4, 'BBQ Beef Ribs',          'Slow-cooked ribs with smoky homemade barbecue sauce',          10, 180,4, '2024-02-04 13:00:00', 8, 4, NULL),
(5, 5, 'Crème Brûlée',           'Classic French custard dessert with caramelized sugar top',    20, 45, 4, '2024-02-05 14:00:00', 5, 6, NULL),
(6, 1, 'Miso Soup',              'Traditional Japanese soup with tofu, seaweed and green onion', 5,  10, 2, '2024-02-06 15:00:00', 3, 2, 2),
(7, 3, 'Gluten-Free Banana Bread','Moist banana bread made without wheat flour',                  10, 60, 8, '2024-02-07 16:00:00', 8, 6, 3);

-- -----------------------------------------------------
-- AllergenComponents (FK: Ingredients, Allergens)
-- -----------------------------------------------------
INSERT INTO `foodfight_db`.`AllergenComponents` (`ingredient_id`, `allergen_id`, `notes`) VALUES
(1, 1, 'Wheat flour contains gluten'),
(2, 3, 'Whole eggs are an allergen'),
(3, 2, 'Butter is a dairy product'),
(4, 2, 'Milk is a dairy product');

-- -----------------------------------------------------
-- RecipeIngredients (FK: Ingredients, Recipes)
-- -----------------------------------------------------
INSERT INTO `foodfight_db`.`RecipeIngredients` (`ingredient_id`, `recipe_id`, `quantity`, `unit`) VALUES
(2, 1, 4,    'whole'),
(9, 1, 1,    'tsp'),
(10,1, 0.5,  'tsp'),
(8, 2, 500,  'g'),
(7, 2, 400,  'g'),
(5, 3, 30,   'ml'),
(6, 3, 2,    'clove'),
(8, 4, 1500, 'g'),
(2, 5, 6,    'whole'),
(4, 5, 500,  'ml');

-- -----------------------------------------------------
-- Likes (FK: Users, Recipes)
-- -----------------------------------------------------
INSERT INTO `foodfight_db`.`Likes` (`user_id`, `recipe_id`, `created_at`) VALUES
(2, 1, '2024-02-10 10:00:00'),
(3, 1, '2024-02-11 11:00:00'),
(4, 1, '2024-02-12 12:00:00'),
(1, 2, '2024-02-10 13:00:00'),
(3, 2, '2024-02-11 14:00:00'),
(1, 5, '2024-02-13 15:00:00'),
(2, 3, '2024-02-14 16:00:00');

-- -----------------------------------------------------
-- Comments (FK: Comments self-ref, Recipes, Users)
-- -----------------------------------------------------
INSERT INTO `foodfight_db`.`Comments` (`comment_id`, `parent_comment_id`, `recipe_id`, `user_id`, `content`, `created_at`) VALUES
(1, NULL, 1, 2, 'Amazing recipe! My family loved it.',          '2024-02-15 10:00:00'),
(2, NULL, 1, 3, 'I added extra pepper, turned out great!',      '2024-02-15 11:00:00'),
(3, 1,    1, 1, 'So glad your family enjoyed it, thank you!',   '2024-02-15 12:00:00'),
(4, NULL, 2, 1, 'The spices are perfectly balanced.',           '2024-02-16 10:00:00'),
(5, NULL, 3, 4, 'Love this vegan option, very filling!',        '2024-02-17 10:00:00'),
(6, 5,    3, 3, 'Thank you! The tahini really makes it.',       '2024-02-17 11:00:00');

-- -----------------------------------------------------
-- Collections (FK: Users)
-- -----------------------------------------------------
INSERT INTO `foodfight_db`.`Collections` (`collection_id`, `account_id`, `name`, `description`, `created_at`) VALUES
(1, 1, 'Italian Favorites',  'My favorite Italian recipes',          '2024-03-01 10:00:00'),
(2, 2, 'Quick Weeknight',    'Recipes I can make in under 30 min',   '2024-03-02 11:00:00'),
(3, 3, 'Plant Based',        'Vegan and vegetarian recipes I love',  '2024-03-03 12:00:00'),
(4, 5, 'Desserts to Try',    'Dessert recipes on my bucket list',    '2024-03-04 13:00:00');

-- -----------------------------------------------------
-- CollectedRecipes (FK: Collections, Recipes)
-- -----------------------------------------------------
INSERT INTO `foodfight_db`.`CollectedRecipes` (`collection_id`, `recipe_id`, `added_at`) VALUES
(1, 1, '2024-03-05 10:00:00'),
(1, 6, '2024-03-05 10:05:00'),
(2, 6, '2024-03-06 11:00:00'),
(3, 3, '2024-03-07 12:00:00'),
(3, 7, '2024-03-07 12:05:00'),
(4, 5, '2024-03-08 13:00:00');

-- -----------------------------------------------------
-- RecipeHashtags (FK: Recipes, HashTags)
-- -----------------------------------------------------
INSERT INTO `foodfight_db`.`RecipeHashtags` (`recipe_id`, `hashtag_id`) VALUES
(1, 1),
(2, 6),
(3, 2),
(3, 5),
(5, 4),
(6, 1),
(7, 3);

-- -----------------------------------------------------
-- Multimedia (FK: Recipes)
-- submission_id and cook_log_id back-filled after
-- -----------------------------------------------------
INSERT INTO `foodfight_db`.`Multimedia` (`multimedia_id`, `recipe_id`, `submission_id`, `cook_log_id`, `file_url`, `mime_type`, `created_at`) VALUES
(1, 1, NULL, NULL, 'https://cdn.example.com/media/carbonara.jpg',    'image/jpeg', '2024-02-01 10:30:00'),
(2, 2, NULL, NULL, 'https://cdn.example.com/media/tikka.jpg',        'image/jpeg', '2024-02-02 11:30:00'),
(3, 3, NULL, NULL, 'https://cdn.example.com/media/buddha.jpg',       'image/jpeg', '2024-02-03 12:30:00'),
(4, 4, NULL, NULL, 'https://cdn.example.com/media/bbqribs.mp4',      'video/mp4',  '2024-02-04 13:30:00'),
(5, 5, NULL, NULL, 'https://cdn.example.com/media/creme.jpg',        'image/jpeg', '2024-02-05 14:30:00'),
(6, NULL, NULL, NULL,'https://cdn.example.com/media/submission1.jpg','image/jpeg', '2024-03-15 10:00:00'),
(7, NULL, NULL, NULL,'https://cdn.example.com/media/cooklog1.jpg',   'image/jpeg', '2024-03-20 10:00:00');

-- -----------------------------------------------------
-- Images (FK: Multimedia — image rows only)
-- -----------------------------------------------------
INSERT INTO `foodfight_db`.`Images` (`multimedia_id`, `alt_text`) VALUES
(1, 'Bowl of spaghetti carbonara with crispy pancetta'),
(2, 'Chicken tikka masala served with basmati rice'),
(3, 'Colorful vegan buddha bowl with tahini dressing'),
(5, 'Crème brûlée with caramelized sugar top'),
(6, 'Game submission photo of plated dish'),
(7, 'Cook log photo showing finished dish');

-- -----------------------------------------------------
-- Videos (FK: Multimedia — video rows only)
-- -----------------------------------------------------
INSERT INTO `foodfight_db`.`Videos` (`multimedia_id`, `thumbnail_url`) VALUES
(4, 'https://cdn.example.com/thumbnails/bbqribs_thumb.jpg');

-- -----------------------------------------------------
-- Games (FK: Recipes)
-- -----------------------------------------------------
INSERT INTO `foodfight_db`.`Games` (`game_id`, `recipe_id`, `name`, `type`, `start_at`, `end_at`, `created_at`) VALUES
(1, 1, 'Pasta Showdown',      'cookoff',   '2024-03-01 00:00:00', '2024-03-07 23:59:59', '2024-02-25 10:00:00'),
(2, 3, 'Vegan Challenge',     'challenge', '2024-03-10 00:00:00', '2024-03-17 23:59:59', '2024-03-05 10:00:00'),
(3, 4, 'BBQ Duel',            'duel',      '2024-03-15 00:00:00', '2024-03-15 23:59:59', '2024-03-12 10:00:00'),
(4, 2, 'Spice Masters Cup',   'cookoff',   '2024-04-01 00:00:00', '2024-04-07 23:59:59', '2024-03-25 10:00:00');

-- -----------------------------------------------------
-- CookOffs (FK: Games)
-- -----------------------------------------------------
INSERT INTO `foodfight_db`.`CookOffs` (`game_id`, `rules_text`, `min_submissions`) VALUES
(1, 'Submit your best pasta dish. Judged on presentation, taste description, and creativity.', 3),
(4, 'Submit a spiced main course dish. Minimum 3 entries required to proceed.',                3);

-- -----------------------------------------------------
-- Duels (FK: Games)
-- -----------------------------------------------------
INSERT INTO `foodfight_db`.`Duels` (`game_id`, `max_participants`) VALUES
(3, 2);

-- -----------------------------------------------------
-- Challenges (FK: Games, ScoringRules)
-- -----------------------------------------------------
INSERT INTO `foodfight_db`.`Challenges` (`game_id`, `begin_at`, `end_at`, `target_condition`, `target_count`, `scoring_rule_id`) VALUES
(2, '2024-03-10 00:00:00', '2024-03-17 23:59:59', 'Cook a vegan recipe each day', 7, 4);

-- -----------------------------------------------------
-- Invites (FK: Users) — game_id back-filled after PvpGames
-- -----------------------------------------------------
INSERT INTO `foodfight_db`.`Invites` (`invite_id`, `sender_id`, `receiver_id`, `game_id`, `status`, `created_at`) VALUES
(1, 2, 4, NULL, 'accepted', '2024-03-12 09:00:00'),
(2, 1, 3, NULL, 'pending',  '2024-03-20 10:00:00');

-- -----------------------------------------------------
-- PvpGames (FK: Invites)
-- -----------------------------------------------------
INSERT INTO `foodfight_db`.`PvpGames` (`pvp_game_id`, `invite_id`, `type`, `created_at`) VALUES
(1, 1, 'duel',    '2024-03-12 10:00:00'),
(2, 2, 'cookoff', '2024-03-20 11:00:00');

-- Back-fill game_id in Invites
UPDATE `foodfight_db`.`Invites` SET `game_id` = 1 WHERE `invite_id` = 1;
UPDATE `foodfight_db`.`Invites` SET `game_id` = 2 WHERE `invite_id` = 2;

-- -----------------------------------------------------
-- Participants (FK: Users, Games)
-- -----------------------------------------------------
INSERT INTO `foodfight_db`.`Participants` (`participant_id`, `game_id`, `user_id`, `joined_at`) VALUES
(1, 1, 1, '2024-03-01 08:00:00'),
(2, 1, 2, '2024-03-01 09:00:00'),
(3, 1, 3, '2024-03-01 10:00:00'),
(4, 2, 3, '2024-03-10 08:00:00'),
(5, 3, 2, '2024-03-15 08:00:00'),
(6, 3, 4, '2024-03-15 08:30:00'),
(7, 4, 1, '2024-04-01 08:00:00'),
(8, 4, 2, '2024-04-01 09:00:00');

-- -----------------------------------------------------
-- Submissions (FK: Participants, Games, Multimedia)
-- -----------------------------------------------------
INSERT INTO `foodfight_db`.`Submissions` (`submission_id`, `participant_id`, `game_id`, `multimedia_id`, `score`, `created_at`) VALUES
(1, 1, 1, 1,    0,  '2024-03-03 12:00:00'),
(2, 2, 1, 2,    0,  '2024-03-04 13:00:00'),
(3, 3, 1, 3,    0,  '2024-03-05 14:00:00'),
(4, 5, 3, 6,    0,  '2024-03-15 10:00:00'),
(5, 6, 3, NULL, 0,  '2024-03-15 11:00:00');

-- Back-fill submission_id in Multimedia
UPDATE `foodfight_db`.`Multimedia` SET `submission_id` = 4 WHERE `multimedia_id` = 6;

-- -----------------------------------------------------
-- Votes (FK: Participants, Submissions)
-- -----------------------------------------------------
INSERT INTO `foodfight_db`.`Votes` (`participant_id`, `submission_id`, `value`, `voted_at`) VALUES
(2, 1, 1, '2024-03-06 10:00:00'),
(3, 1, 1, '2024-03-06 11:00:00'),
(1, 2, 1, '2024-03-06 12:00:00'),
(3, 2, 1, '2024-03-06 13:00:00'),
(1, 3, 1, '2024-03-06 14:00:00'),
(2, 3, 1, '2024-03-06 15:00:00');

-- -----------------------------------------------------
-- UserAchievements (FK: Users, Achievements)
-- -----------------------------------------------------
INSERT INTO `foodfight_db`.`UserAchievements` (`user_id`, `achievement_id`, `earned_at`) VALUES
(1, 1, '2024-02-01 10:30:00'),
(1, 2, '2024-02-07 16:30:00'),
(2, 1, '2024-02-02 11:30:00'),
(3, 1, '2024-02-03 12:30:00'),
(3, 5, '2024-03-07 10:00:00'),
(5, 1, '2024-02-05 14:30:00');

-- -----------------------------------------------------
-- CookLog (FK: Users, Recipes, Multimedia)
-- -----------------------------------------------------
INSERT INTO `foodfight_db`.`CookLogs` (`account_id`, `recipe_id`, `multimedia_id`, `first_cooked_at`, `last_cooked_at`, `cook_count`) VALUES
(1, 1, NULL, '2024-02-01 18:00:00', '2024-03-15 19:00:00', 5),
(2, 2, 7,    '2024-02-10 18:00:00', '2024-03-20 19:00:00', 3),
(3, 3, NULL, '2024-02-15 18:00:00', '2024-03-25 19:00:00', 4),
(4, 4, NULL, '2024-02-20 18:00:00', '2024-02-20 18:00:00', 1),
(5, 5, NULL, '2024-02-25 18:00:00', '2024-03-10 19:00:00', 2);

-- Back-fill cook_log_id in Multimedia
UPDATE `foodfight_db`.`Multimedia` SET `cook_log_id` = 2 WHERE `multimedia_id` = 7;

-- -----------------------------------------------------
-- UserRoles (FK: Users, Roles)
-- -----------------------------------------------------
INSERT INTO `foodfight_db`.`UserRoles` (`user_id`, `role_id`, `granted_at`, `granted_by`) VALUES
(6, 1, '2024-01-01 00:00:00', NULL),
(1, 3, '2024-01-10 09:05:00', 6),
(2, 3, '2024-01-11 10:05:00', 6),
(3, 3, '2024-01-12 11:05:00', 6),
(4, 3, '2024-01-13 12:05:00', 6),
(5, 3, '2024-01-14 13:05:00', 6);

-- -----------------------------------------------------
-- RolePermissions (FK: Roles, Actions)
-- -----------------------------------------------------
INSERT INTO `foodfight_db`.`RolePermissions` (`role_id`, `action_id`, `is_enabled`, `created_at`) VALUES
(1, 1, 1, '2024-01-01 00:00:00'),
(1, 2, 1, '2024-01-01 00:00:00'),
(1, 3, 1, '2024-01-01 00:00:00'),
(1, 4, 1, '2024-01-01 00:00:00'),
(1, 5, 1, '2024-01-01 00:00:00'),
(2, 3, 1, '2024-01-01 00:00:00'),
(2, 6, 1, '2024-01-01 00:00:00'),
(3, 1, 1, '2024-01-01 00:00:00'),
(3, 6, 1, '2024-01-01 00:00:00');

-- -----------------------------------------------------
-- AuditLogs (FK: Users, Actions)
-- -----------------------------------------------------
INSERT INTO `foodfight_db`.`AuditLogs` (`audit_id`, `user_id`, `action_id`, `event_type`, `payload`, `ip_address`, `created_at`) VALUES
(1, 1, 1, 'recipe.created',  '{"recipe_id": 1, "title": "Spaghetti Carbonara"}', '192.168.1.1', '2024-02-01 10:00:00'),
(2, 2, 1, 'recipe.created',  '{"recipe_id": 2, "title": "Chicken Tikka Masala"}','192.168.1.2', '2024-02-02 11:00:00'),
(3, 6, 4, 'user.banned',     '{"target_user_id": 4}',                            '192.168.1.6', '2024-02-10 09:00:00'),
(4, 3, 1, 'recipe.created',  '{"recipe_id": 3, "title": "Vegan Buddha Bowl"}',   '192.168.1.3', '2024-02-03 12:00:00'),
(5, 6, 2, 'recipe.deleted',  '{"recipe_id": 7}',                                 '192.168.1.6', '2024-04-01 10:00:00');