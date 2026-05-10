# models.py
#
# This file is where you define your ORM models. Models represent tables in the database,
# and each instance of a model corresponds to a row in that table.
#
# Models should inherit from the `Base` class, which provides methods for interacting with the database,
# such as saving records, querying, and deleting.

from datetime import datetime

from orm.columns import Column
from orm.datatypes import (Integer, String, Boolean, Float)
from orm.base import Base

from orm.relationships import Relation


class User(Base):
    # match exactly the name of your table (case-sensitive)
    __tablename__ = "Users"

    # properties they need to match exactly the names of your attributes in this table
    user_id = Column(Integer, primary_key=True, auto_increment=True)

    username = Column(String, unique=True)
    email = Column(String, unique=True)
    password = Column(String)

    profile_image_url = Column(String)
    display_name = Column(String)
    first_name = Column(String)
    last_name = Column(String)
    created_at = Column(datetime)

    account = Relation(
        "Account",
        foreign_key="user_id",
        many=False,
        backreference="user")

    logins = Relation(
        "Login",
        foreign_key="user_id",
        many=True,
        backreference="user")

    recipes = Relation(
        "Recipe",
        foreign_key="user_id",
        many=True,
        backreference="user"
    )

    comments = Relation(
        "Comment",
        foreign_key="user_id",
        many=True,
        backreference="user"
    )

    likes = Relation(
        "Like",
        foreign_key="user_id",
        many=True,
        backreference="user"
    )

    participants = Relation(
        "Participant",
        foreign_key="user_id",
        many=True,
        backreference="user"
    )

    notifications = Relation(
        "Notification",
        foreign_key="user_id",
        many=True,
        backreference="user"
    )

    def __repr__(self):
        return f"User(user_id: {self.user_id}, username: {self.username})"


class Account(Base):
    __tablename__ = 'Accounts'

    account_id = Column(Integer, primary_key=True, auto_increment=True)
    user_id = Column(Integer, primary_key=True, foreign_key=True, on_delete = "CASCADE")

    created_at = Column(datetime)

    collections = Relation(
        "Collection",
        foreign_key="account_id",
        many=True,
        backreference="account"
    )

    cook_logs = Relation(
        "CookLog",
        foreign_key="account_id",
        many=True,
        backreference="account"
    )

    def __repr__(self):
        return f"Account(account_id {self.account_id}, user_id {self.user_id})"

class Achievement(Base):
    __tablename__ = 'Achievements'

    achievement_id = Column(Integer, primary_key=True, nullable=False, auto_increment=True)

    name = Column(String, nullable=False)
    code = Column(String, nullable=False, unique=True)
    description = Column(String)
    points = Column(Integer, nullable=False, default=0)

    def __repr__(self):
        return f"Achievement(achievement_id: {self.achievement_id}, code: {self.code}, description: {self.description}, name: {self.name})"


class Action(Base):
    __tablename__ = "Actions"

    action_id = Column(Integer, primary_key=True, nullable=False, auto_increment=True)

    code = Column(String, nullable=False, unique=True)
    description = Column(String)
    created_at = Column(datetime, nullable=False)

    role_permissions = Relation(
        "RolePermission",
        foreign_key="action_id",
        many=True,
        backreference="action"
    )

    audit_logs = Relation(
        "AuditLog",
        foreign_key="action_id",
        many=True,
        backreference="action"
    )

    def __repr__(self):
        return f"Action(action_id: {self.action_id}, code: {self.code})"


class Admin(Base):
    __tablename__ = "Admins"

    user_id = Column(Integer, primary_key=True, nullable=False,
                              foreign_key=True, on_delete="CASCADE", on_update="CASCADE")

    granted_at = Column(datetime)
    granted_by = Column(Integer, foreign_key=True, on_delete="SET NULL", on_update="CASCADE")

    def __repr__(self):
        return f"Admin(user_id: {self.user_id}, granted_by: {self.granted_by})"


class Allergen(Base):
    __tablename__ = "Allergens"

    allergen_id = Column(Integer, primary_key=True, nullable=False)

    name = Column(String, nullable=False, unique=True)
    severity = Column(String)

    components = Relation(
        "AllergenComponent",
        foreign_key="allergen_id",
        many=True,
        backreference="allergen"
    )

    def __repr__(self):
        return f"Allergen(allergen_id: {self.allergen_id}, name: {self.name})"


class Ingredient(Base):
    __tablename__ = "Ingredients"

    ingredient_id = Column(Integer, primary_key=True, nullable=False, auto_increment=True)
    name = Column(String, nullable=False, unique=True)
    canonical_unit = Column(String)

    recipe_links = Relation(
        "RecipeIngredient",
        foreign_key="ingredient_id",
        many=True,
        backreference="ingredient"
    )

    allergen_components = Relation(
        "AllergenComponent",
        foreign_key="ingredient_id",
        many=True,
        backreference="ingredient"
    )

    def __repr__(self):
        return f"Ingredient(ingredient_id: {self.ingredient_id}, name: {self.name})"


class AllergenComponent(Base):
    __tablename__ = "AllergenComponents"

    ingredient_id = Column(Integer, primary_key=True, nullable=False,
                                    foreign_key=True, on_delete="CASCADE", on_update="CASCADE")
    allergen_id = Column(Integer, primary_key=True, nullable=False,
                                  foreign_key=True, on_delete="CASCADE", on_update="CASCADE")
    notes = Column(String)

    def __repr__(self):
        return f"AllergenComponent(ingredient_id: {self.ingredient_id}, allergen_id: {self.allergen_id})"


class AuditLog(Base):
    __tablename__ = "AuditLogs"

    audit_id = Column(Integer, primary_key=True, nullable=False, auto_increment=True)
    user_id = Column(Integer, foreign_key=True,
                     on_delete="SET NULL", on_update="CASCADE")
    action_id = Column(Integer, foreign_key=True,
                       on_delete="SET NULL", on_update="CASCADE")

    event_type = Column(String, nullable=False)
    payload = Column(String)
    ip_address = Column(String)
    created_at = Column(datetime, nullable=False)

    def __repr__(self):
        return f"AuditLog(audit_id: {self.audit_id}, event_type: {self.event_type})"


class Block(Base):
    __tablename__ = "Blocks"

    requester_id = Column(Integer, primary_key=True, nullable=False,
                                   foreign_key=True, on_delete="CASCADE")
    target_id = Column(Integer, primary_key=True, nullable=False,
                                foreign_key=True, on_delete="CASCADE")
    created_at = Column(datetime, nullable=False)

    def __repr__(self):
        return f"Block(requester_id: {self.requester_id}, target_id: {self.target_id})"


class ScoringRule(Base):
    __tablename__ = "ScoringRules"

    scoring_rule_id = Column(Integer, primary_key=True, nullable=False, auto_increment=True)

    action_name = Column(String, nullable=False)
    game_type = Column(String, nullable=False)
    points = Column(Integer, nullable=False, default=0)
    description = Column(String)
    created_at = Column(datetime, nullable=False)

    def __repr__(self):
        return f"ScoringRule(scoring_rule_id: {self.scoring_rule_id}, points: {self.points})"


class Cuisine(Base):
    __tablename__ = "Cuisines"

    cuisine_id = Column(Integer, primary_key=True, nullable=False, auto_increment=True)

    name = Column(String, nullable=False, unique=True)
    description = Column(String)
    region = Column(String)

    recipes = Relation(
        "Recipe",
        foreign_key="cuisine_id",
        many=True,
        backreference="cuisine"
    )

    def __repr__(self):
        return f"Cuisine(cuisine_id: {self.cuisine_id}, name: {self.name})"


class Diet(Base):
    __tablename__ = "Diets"

    diet_id = Column(Integer, primary_key=True, nullable=False, auto_increment=True)

    name = Column(String, nullable=False, unique=True)
    description = Column(String)
    restrictions = Column(String, nullable=False)

    recipes = Relation(
        "Recipe",
        foreign_key="diet_id",
        many=True,
        backreference="diet"
    )

    def __repr__(self):
        return f"Diet(diet_id: {self.diet_id}, name: {self.name})"


class Course(Base):
    __tablename__ = "Courses"

    course_id = Column(Integer, primary_key=True, nullable=False, auto_increment=True)

    name = Column(String, nullable=False, unique=True)
    description = Column(String)
    typical_order = Column(Integer)

    recipes = Relation(
        "Recipe",
        foreign_key="course_id",
        many=True,
        backreference="course"
    )

    def __repr__(self):
        return f"Course(course_id: {self.course_id}, name: {self.name})"


class Recipe(Base):
    __tablename__ = "Recipes"

    recipe_id = Column(Integer, primary_key=True, nullable=False, auto_increment=True)

    # FKs
    user_id = Column(Integer, foreign_key=True, on_delete="SET NULL", on_update="CASCADE")
    cuisine_id = Column(Integer, foreign_key=True, on_delete="SET NULL", on_update="CASCADE")
    course_id = Column(Integer, foreign_key=True) # NO ACTION on_delete, on_update
    diet_id = Column(Integer, foreign_key=True)   # NO ACTION on_delete, on_update

    title = Column(String)
    description = Column(String)
    prep_time_minutes = Column(Integer)
    cook_time_minutes = Column(Integer)
    serves = Column(Integer)
    created_at = Column(datetime)

    ingredients = Relation(
        "RecipeIngredient",
        foreign_key="recipe_id",
        many=True,
        backreference="recipe"
    )

    comments = Relation(
        "Comment",
        foreign_key="recipe_id",
        many=True,
        backreference="recipe"
    )

    likes = Relation(
        "Like",
        foreign_key="recipe_id",
        many=True,
        backreference="recipe"
    )

    hashtags = Relation(
        "RecipeHashtag",
        foreign_key="recipe_id",
        many=True,
        backreference="recipe"
    )

    multimedia_items = Relation(
        "Multimedia",
        foreign_key="recipe_id",
        many=True,
        backreference="recipe"
    )

    games = Relation(
        "Game",
        foreign_key="recipe_id",
        many=True,
        backreference="recipe"
    )

    collected_in = Relation(
        "CollectedRecipe",
        foreign_key="recipe_id",
        many=True,
        backreference="recipe"
    )

    cook_logs = Relation(
        "CookLog",
        foreign_key="recipe_id",
        many=True,
        backreference="recipe"
    )

    def __repr__(self):
        return f"Recipe(recipe_id: {self.recipe_id}, title: {self.title})"


class Game(Base):
    __tablename__ = "Games"

    game_id = Column(Integer, primary_key=True, nullable=False, auto_increment=True)
    recipe_id = Column(Integer, foreign_key=True, on_delete="SET NULL", on_update="CASCADE")

    name = Column(String)
    type = Column(String)
    start_at = Column(datetime)
    end_at = Column(datetime)
    created_at = Column(datetime)

    participants = Relation(
        "Participant",
        foreign_key="game_id",
        many=True,
        backreference="game"
    )

    submissions = Relation(
        "Submission",
        foreign_key="game_id",
        many=True,
        backreference="game"
    )

    challenge = Relation(
        "Challenge",
        foreign_key="game_id",
        many=False,
        backreference="game"
    )

    cookoff = Relation(
        "CookOff",
        foreign_key="game_id",
        many=False,
        backreference="game"
    )

    duel = Relation(
        "Duel",
        foreign_key="game_id",
        many=False,
        backreference="game"
    )

    invites = Relation(
        "Invite",
        foreign_key="game_id",
        many=True,
        backreference="game"
    )

    def __repr__(self):
        return f"Game(game_id: {self.game_id}, name: {self.name})"


class Challenge(Base):
    __tablename__ = "Challenges"

    # PKFK
    game_id = Column(Integer, primary_key=True, nullable=False,
                              foreign_key=True, on_delete="CASCADE", on_update="CASCADE")

    begin_at = Column(datetime)
    end_at = Column(datetime)
    target_condition = Column(String)
    target_count = Column(Integer)

    scoring_rule_id = Column(Integer, foreign_key=True, on_delete="SET NULL", on_update="CASCADE")

    def __repr__(self):
        return f"Challenge(game_id: {self.game_id}, target_condition: {self.target_condition})"


class Collection(Base):
    __tablename__ = "Collections"

    collection_id = Column(Integer, primary_key=True, nullable=False, auto_increment=True)

    account_id = Column(Integer, nullable=False, foreign_key=True,
                        on_delete="CASCADE", on_update="CASCADE")

    name = Column(String, nullable=False)
    description = Column(String)
    created_at = Column(datetime, nullable=False)

    collected_recipes = Relation(
        "CollectedRecipe",
        foreign_key="collection_id",
        many=True,
        backreference="collection"
    )

    def __repr__(self):
        return f"Collection(collection_id: {self.collection_id}, name: {self.name})"


class CollectedRecipe(Base):
    __tablename__ = "CollectedRecipes"

    # PKFKs
    collection_id = Column(Integer, primary_key=True, nullable=False,
                                    foreign_key=True, on_delete="CASCADE", on_update="CASCADE")
    recipe_id = Column(Integer, primary_key=True, nullable=False,
                                foreign_key=True, on_delete="CASCADE", on_update="CASCADE")

    added_at = Column(datetime, nullable=False)

    def __repr__(self):
        return f"CollectedRecipe(collection_id: {self.collection_id}, recipe_id: {self.recipe_id})"


class Comment(Base):
    __tablename__ = "Comments"

    # PK; comment_id made unique to avoid duplicate ids given comments made by same user_id under the same recipe_id
    comment_id = Column(Integer, primary_key=True, nullable=False, unique=True, auto_increment=True)

    # PKFKs
    recipe_id = Column(Integer, nullable=False, primary_key=True,
                     foreign_key=True, on_delete="CASCADE", on_update="CASCADE")
    user_id = Column(Integer, nullable=False, primary_key=True,
                     foreign_key=True, on_delete="CASCADE", on_update="CASCADE")

    # FK
    parent_comment_id = Column(Integer, foreign_key=True, on_delete="CASCADE", on_update="CASCADE")

    content = Column(String)
    created_at = Column(datetime)

    replies = Relation(
        "Comment",
        foreign_key="parent_comment_id",
        local_key="comment_id",
        many=True,
        backreference="parent_comment"
    )

    def __repr__(self):
        return f"Comment(comment_id: {self.comment_id}, recipe_id: {self.recipe_id})"


class Participant(Base):
    __tablename__ = "Participants"

    participant_id = Column(Integer, primary_key=True, nullable=False, auto_increment=True)
    game_id = Column(Integer, nullable=False, foreign_key=True,
                     on_delete="CASCADE", on_update="CASCADE")
    user_id = Column(Integer, nullable=False, foreign_key=True,
                     on_delete="CASCADE", on_update="CASCADE")
    joined_at = Column(datetime)

    submissions = Relation(
        "Submission",
        foreign_key="participant_id",
        many=True,
        backreference="participant"
    )

    votes = Relation(
        "Vote",
        foreign_key="participant_id",
        many=True,
        backreference="participant"
    )

    def __repr__(self):
        return f"Participant(participant_id: {self.participant_id}, game_id: {self.game_id}, user_id: {self.user_id})"


class Submission(Base):
    __tablename__ = "Submissions"

    submission_id = Column(Integer, primary_key=True, nullable=False, auto_increment=True)

    participant_id = Column(Integer, nullable=False, foreign_key=True, on_delete="CASCADE", on_update="CASCADE")
    game_id = Column(Integer, nullable=False, foreign_key=True, on_delete="CASCADE", on_update="CASCADE")
    multimedia_id = Column(Integer, foreign_key=True, on_delete="SET NULL", on_update="CASCADE")

    score = Column(Integer, default=0)
    created_at = Column(datetime, nullable=False)

    votes = Relation(
        "Vote",
        foreign_key="submission_id",
        many=True,
        backreference="submission"
    )

    multimedia_items = Relation(
        "Multimedia",
        foreign_key="submission_id",
        many=True,
        backreference="submission"
    )

    def __repr__(self):
        return f"Submission(submission_id: {self.submission_id}, participant_id: {self.participant_id})"

class Multimedia(Base):
    __tablename__ = "Multimedia"

    multimedia_id = Column(Integer, primary_key=True, nullable=False, auto_increment=True)

    # FKs
    recipe_id = Column(Integer, foreign_key=True, on_delete="SET NULL", on_update="CASCADE")
    submission_id = Column(Integer, foreign_key=True, on_delete="SET NULL", on_update="CASCADE")
    cook_log_id = Column(Integer, foreign_key=True, on_delete="SET NULL", on_update="CASCADE")

    file_url = Column(String, nullable=False)
    media_type = Column(String) # changed from mime_type.... whatever that is
    created_at = Column(datetime, nullable=False)

    image = Relation(
        "Image",
        foreign_key="multimedia_id",
        many=False,
        backreference="multimedia"
    )

    video = Relation(
        "Video",
        foreign_key="multimedia_id",
        many=False,
        backreference="multimedia"
    )

    def __repr__(self):
        return f"Multimedia(multimedia_id: {self.multimedia_id}, file_url: {self.file_url})"


class CookLog(Base):
    __tablename__ = "CookLogs"

    # PKFKs
    account_id = Column(Integer, primary_key=True, nullable=False,
                                 foreign_key=True, on_delete="CASCADE", on_update="CASCADE")
    recipe_id = Column(Integer, primary_key=True, nullable=False,
                                foreign_key=True, on_delete="CASCADE", on_update="CASCADE")
    # FK
    multimedia_id = Column(Integer, foreign_key=True, on_delete="SET NULL", on_update="CASCADE")

    first_cooked_at = Column(datetime)
    last_cooked_at = Column(datetime)
    cook_count = Column(Integer, nullable=False, default=1)

    multimedia_items = Relation(
        "Multimedia",
        foreign_key="cook_log_id",
        many=True,
        backreference="cook_log"
    )

    def __repr__(self):
        return f"CookLog(account_id: {self.account_id}, recipe_id: {self.recipe_id})"


class CookOff(Base):
    __tablename__ = "CookOffs"

    game_id = Column(Integer, primary_key=True, nullable=False,
                              foreign_key=True, on_delete="CASCADE", on_update="CASCADE")

    rules_text = Column(String)
    min_submissions = Column(Integer)

    def __repr__(self):
        return f"CookOff(game_id: {self.game_id})"


class Duel(Base):
    __tablename__ = "Duels"

    game_id = Column(Integer, primary_key=True, nullable=False,
                              foreign_key=True, on_delete="CASCADE", on_update="CASCADE")

    max_participants = Column(Integer)

    def __repr__(self):
        return f"Duel(game_id: {self.game_id}, max_participants: {self.max_participants})"


class Friendship(Base):
    __tablename__ = "Friendships"

    # PKFKs
    user_id_a = Column(Integer, primary_key=True, nullable=False,
                                foreign_key=True, on_delete="CASCADE")
    user_id_b = Column(Integer, primary_key=True, nullable=False,
                                foreign_key=True, on_delete="CASCADE")

    status = Column(String, nullable=False)
    created_at = Column(datetime, nullable=False)
    accepted_at = Column(datetime)

    def __repr__(self):
        return f"Friendship(user_id_a: {self.user_id_a}, user_id_b: {self.user_id_b}, status: {self.status})"


class Hashtag(Base):
    __tablename__ = "Hashtags"

    hashtag_id = Column(Integer, primary_key=True, nullable=False, auto_increment=True)

    tag_text = Column(String, nullable=False, unique=True)
    created_at = Column(datetime, nullable=False)

    recipe_links = Relation(
        "RecipeHashtag",
        foreign_key="hashtag_id",
        many=True,
        backreference="hashtag"
    )

    def __repr__(self):
        return f"Hashtag(hashtag_id: {self.hashtag_id}, tag_text: {self.tag_text})"


class Image(Base):
    __tablename__ = "Images"

    # PFKF
    multimedia_id = Column(Integer, primary_key=True, nullable=False,
                                    foreign_key=True, on_delete="CASCADE", on_update="CASCADE")
    alt_text = Column(String)

    def __repr__(self):
        return f"Image(multimedia_id: {self.multimedia_id})"


class PvpGame(Base):
    __tablename__ = "PvpGames"

    pvp_game_id = Column(Integer, primary_key=True, nullable=False, auto_increment=True)

    invite_id = Column(Integer, foreign_key=True, on_delete="SET NULL", on_update="CASCADE")

    type = Column(String, nullable=False)
    created_at = Column(datetime, nullable=False)

    def __repr__(self):
        return f"PvpGame(pvp_game_id: {self.pvp_game_id}, type: {self.type})"


class Invite(Base):
    __tablename__ = "Invites"

    invite_id = Column(Integer, primary_key=True, nullable=False, auto_increment=True)

    sender_id = Column(Integer, nullable=False, foreign_key=True, on_delete="CASCADE", on_update="CASCADE")
    receiver_id = Column(Integer, nullable=False, foreign_key=True, on_delete="CASCADE", on_update="CASCADE")
    game_id = Column(Integer, foreign_key=True, on_delete="SET NULL", on_update="CASCADE")

    status = Column(String, nullable=False, default="pending")
    created_at = Column(datetime, nullable=False)

    def __repr__(self):
        return f"Invite(invite_id: {self.invite_id}, sender_id: {self.sender_id}, receiver_id: {self.receiver_id})"


class Like(Base):
    __tablename__ = "Likes"

    # PKFKs
    user_id = Column(Integer, primary_key=True, nullable=False,
                              foreign_key=True, on_delete="CASCADE", on_update="CASCADE")
    recipe_id = Column(Integer, primary_key=True, nullable=False,
                                foreign_key=True, on_delete="CASCADE", on_update="CASCADE")

    created_at = Column(datetime, nullable=False)

    def __repr__(self):
        return f"Like(user_id: {self.user_id}, recipe_id: {self.recipe_id})"


class Login(Base):
    __tablename__ = "Logins"

    login_id = Column(Integer, primary_key=True, nullable=False, auto_increment=True)

    #PKFKs
    user_id = Column(Integer, primary_key=True, nullable=False,
                              foreign_key=True, on_delete="CASCADE")
    account_id = Column(Integer, primary_key=True, nullable=False,
                                 foreign_key=True, on_delete="CASCADE")

    logged_in_at = Column(datetime, nullable=False)
    is_active = Column(Boolean, default=1)

    def __repr__(self):
        return f"Login(login_id: {self.login_id}, account_id: {self.account_id})"


class NotificationType(Base):
    __tablename__ = "NotificationTypes"

    notification_type_id = Column(Integer, primary_key=True, nullable=False, auto_increment=True)

    type_name = Column(String, nullable=False, unique=True)
    description = Column(String)

    notifications = Relation(
        "Notification",
        foreign_key="notification_type_id",
        many=True,
        backreference="notification_type"
    )

    def __repr__(self):
        return f"NotificationType(notification_type_id: {self.notification_type_id}, type_name: {self.type_name})"


class Notification(Base):
    __tablename__ = "Notifications"

    notification_id = Column(Integer, primary_key=True, nullable=False, auto_increment=True)

    user_id = Column(Integer, nullable=False, foreign_key=True,
                     on_delete="CASCADE", on_update="CASCADE")
    notification_type_id = Column(Integer, nullable=False,
                                  foreign_key=True, on_delete="RESTRICT", on_update="CASCADE")

    is_read = Column(Boolean, nullable=False, default=0)
    created_at = Column(datetime, nullable=False)

    def __repr__(self):
        return f"Notification(notification_id: {self.notification_id}, user_id: {self.user_id})"


class RecipeHashtag(Base):
    __tablename__ = "RecipeHashtags"

    # PKFKs
    recipe_id = Column(Integer, primary_key=True, nullable=False,
                                foreign_key=True, on_delete="CASCADE", on_update="CASCADE")
    hashtag_id = Column(Integer, primary_key=True, nullable=False,
                                 foreign_key=True, on_delete="CASCADE", on_update="CASCADE")

    def __repr__(self):
        return f"RecipeHashtag(recipe_id: {self.recipe_id}, hashtag_id: {self.hashtag_id})"


class RecipeIngredient(Base):
    __tablename__ = "RecipeIngredients"

    ingredient_id = Column(Integer, primary_key=True, nullable=False,
                                    foreign_key=True, on_delete="CASCADE", on_update="CASCADE")
    recipe_id = Column(Integer, primary_key=True, nullable=False,
                                foreign_key=True, on_delete="CASCADE", on_update="CASCADE")

    quantity = Column(Float)
    unit = Column(String)

    def __repr__(self):
        return f"RecipeIngredient(ingredient_id: {self.ingredient_id}, recipe_id: {self.recipe_id})"


class Role(Base):
    __tablename__ = "Roles"

    role_id = Column(Integer, primary_key=True, nullable=False, auto_increment=True)

    name = Column(String, nullable=False, unique=True)
    description = Column(String)
    created_at = Column(datetime, nullable=False)

    permissions = Relation(
        "RolePermission",
        foreign_key="role_id",
        many=True,
        backreference="role"
    )

    user_roles = Relation(
        "UserRole",
        foreign_key="role_id",
        many=True,
        backreference="role"
    )

    def __repr__(self):
        return f"Role(role_id: {self.role_id}, name: {self.name})"


class RolePermission(Base):
    __tablename__ = "RolePermissions"

    # PKFKs
    role_id = Column(Integer, primary_key=True, nullable=False,
                              foreign_key=True, on_delete="CASCADE", on_update="CASCADE")
    action_id = Column(Integer, primary_key=True, nullable=False,
                                foreign_key=True, on_delete="CASCADE", on_update="CASCADE")

    is_enabled = Column(Boolean, nullable=False, default=1)
    created_at = Column(datetime, nullable=False)

    def __repr__(self):
        return f"RolePermission(role_id: {self.role_id}, action_id: {self.action_id})"


class UserAchievement(Base):
    __tablename__ = "UserAchievements"

    # PKFKs
    user_id = Column(Integer, primary_key=True, nullable=False,
                              foreign_key=True, on_delete="CASCADE", on_update="CASCADE")
    achievement_id = Column(Integer, primary_key=True, nullable=False,
                                     foreign_key=True, on_delete="CASCADE", on_update="CASCADE")

    earned_at = Column(datetime, nullable=False)

    user_achievements = Relation(
        "UserAchievement",
        foreign_key="achievement_id",
        many=True,
        backreference="achievement"
    )

    def __repr__(self):
        return f"UserAchievement(user_id: {self.user_id}, achievement_id: {self.achievement_id})"


class UserRole(Base):
    __tablename__ = "UserRoles"

    # PKFKs
    user_id = Column(Integer, primary_key=True, nullable=False,
                              foreign_key=True, on_delete="CASCADE", on_update="CASCADE")
    role_id = Column(Integer, primary_key=True, nullable=False,
                              foreign_key=True, on_delete="CASCADE", on_update="CASCADE")

    # (other admin user_id)
    granted_by = Column(Integer, foreign_key=True, on_delete="SET NULL", on_update="CASCADE")

    granted_at = Column(datetime, nullable=False)

    def __repr__(self):
        return f"UserRole(user_id: {self.user_id}, role_id: {self.role_id})"


class Video(Base):
    __tablename__ = "Videos"

    multimedia_id = Column(Integer, primary_key=True, nullable=False,
                                    foreign_key=True, on_delete="CASCADE", on_update="CASCADE")

    thumbnail_url = Column(String)

    def __repr__(self):
        return f"Video(multimedia_id: {self.multimedia_id})"


class Vote(Base):
    __tablename__ = "Votes"

    participant_id = Column(Integer, primary_key=True, nullable=False,
                                     foreign_key=True, on_delete="CASCADE", on_update="CASCADE")
    submission_id = Column(Integer, primary_key=True, nullable=False,
                                    foreign_key=True, on_delete="CASCADE", on_update="CASCADE")

    value = Column(Integer, nullable=False, default=1)
    voted_at = Column(datetime, nullable=False)

    def __repr__(self):
        return f"Vote(participant_id: {self.participant_id}, submission_id: {self.submission_id})"

# added by business-rules, needs a model for domains.py to interact with
class MonthlyCookingSummary(Base):
    table_name = "MonthlyCookingSummary"

    def __init__(
        self,
        account_id,
        summary_year,
        summary_month,
        total_cook_count=0,
        unique_recipes_count=0,
        media_count=0,
        created_at=None,
    ):
        self.account_id = account_id
        self.summary_year = summary_year
        self.summary_month = summary_month
        self.total_cook_count = total_cook_count
        self.unique_recipes_count = unique_recipes_count
        self.media_count = media_count
        self.created_at = created_at
