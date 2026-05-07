"""
recipes.py
==========
Api calls for recipes
    create_recipe()
    get_recipe()
    update_recipe()
    get_recipes_by_user()
    add_ingredient_to_recipe()
    remove_ingredient_from_recipe()
    tag_recipe()
"""

from models.models import Recipe, RecipeIngredient, Ingredient, RecipeHashtag, Hashtag, User
from datetime import datetime

from services.auth import validate_session


# ---------------------------------------------------------------------------
# Private helpers
# ---------------------------------------------------------------------------

def _get_recipe_or_raise(recipe_id: int) -> Recipe:
    """Fetch a recipe by ID or raise RuntimeError if not found."""
    if recipe_id is None:
        raise ValueError("recipe_id is required.")
    recipe = Recipe.get(recipe_id)
    if not recipe:
        raise RuntimeError(f"No recipe found with recipe_id={recipe_id}.")
    return recipe


# ---------------------------------------------------------------------------
# Public API
# ---------------------------------------------------------------------------

def create_recipe(
    login_id: int,
    title: str,
    description: str = None,
    cuisine_id: int = None,
    course_id: int = None,
    diet_id: int = None,
    prep_time_minutes: int = None,
    cook_time_minutes: int = None,
    serves: int = None,
) -> Recipe:
    """
    Creates a new recipe and persists it to the database.

    Args:
        login_id:           ID for the current login session.
        title:              Title of the recipe.
        description:        Optional description of the recipe.
        cuisine_id:         Optional FK to Cuisines table.
        course_id:          Optional FK to Courses table.
        diet_id:            Optional FK to Diets table.
        prep_time_minutes:  Optional preparation time in minutes.
        cook_time_minutes:  Optional cooking time in minutes.
        serves:             Optional number of servings.

    Returns:
        The newly created Recipe instance (with recipe_id populated).

    Raises:
        ValueError:  On missing or invalid input.
        RuntimeError: On DB errors.
    """
    session = validate_session(login_id)
    user_id = session.user_id

    title = title.strip() if title else ""
    if not title:
        raise ValueError("Recipe title cannot be empty.")

    recipe = Recipe(
        user_id=user_id,
        title=title,
        description=description,
        cuisine_id=cuisine_id,
        course_id=course_id,
        diet_id=diet_id,
        prep_time_minutes=prep_time_minutes,
        cook_time_minutes=cook_time_minutes,
        serves=serves,
        created_at=datetime.now(),
    )

    recipe.save()
    return recipe


def get_recipe(recipe_id: int) -> Recipe:
    """
    Retrieves a recipe by its primary key.

    Args:
        recipe_id: The recipe's integer ID.

    Returns:
        The matching Recipe instance.

    Raises:
        ValueError:   If recipe_id is missing.
        RuntimeError: If no recipe with that ID exists.
    """

    if recipe_id is None:
        raise ValueError("recipe_id is required.")

    return _get_recipe_or_raise(recipe_id)


def get_recipes_by_user(user_id: int) -> list[Recipe]:
    """
    Retrieves all recipes created by a given user.

    Args:
        user_id: The user's integer ID.

    Returns:
        A list of Recipe instances (empty list if none found).

    Raises:
        ValueError: If user_id is missing.
    """
    if user_id is None:
        raise ValueError("user_id is required.")

    if not User.get(user_id):
        raise RuntimeError(f"No user found with user_id={user_id}.")

    return Recipe.query(user_id=user_id)


def update_recipe(login_id: int, recipe_id: int, **fields) -> Recipe:
    """
    Updates one or more fields on an existing recipe.

    Args:
        login_id: The ID for the current login session
        recipe_id: The ID of the recipe to update.
        **fields:  Keyword arguments matching Recipe column names and their new values.

    Returns:
        The updated Recipe instance.

    Raises:
        ValueError:   If recipe_id is missing or title is being set to empty.
        RuntimeError: If no recipe with that ID exists.
    """

    if recipe_id is None:
        raise ValueError("recipe_id is required.")

    if login_id is None:
        raise ValueError("login_id is required.")

    recipe = _get_recipe_or_raise(recipe_id)

    session = validate_session(login_id)
    if session.user_id != recipe.user_id:
        raise PermissionError("You can only update your own recipes.")

    UPDATABLE_FIELDS = {"title", "description", "cuisine_id", "course_id",
                        "diet_id", "prep_time_minutes", "cook_time_minutes", "serves"}
    invalid = set(fields) - UPDATABLE_FIELDS
    if invalid:
        raise ValueError(f"Invalid fields: {invalid}")

    # Guard against blanking out the title
    if "title" in fields:
        fields["title"] = fields["title"].strip()
        if not fields["title"]:
            raise ValueError("Recipe title cannot be empty.")

    for key, value in fields.items():
        setattr(recipe, key, value)

    recipe.save()
    return recipe


def delete_recipe(login_id: int, recipe_id: int) -> bool:
    """
    Permanently deletes a recipe. Cascading deletes on RecipeIngredients,
    RecipeHashtags, and CollectedRecipes are handled at the DB level.

    Args:
        login_id:      The ID for the current login session
        recipe_id: The ID of the recipe to delete.

    Returns:
        True if the recipe was successfully deleted.

    Raises:
        ValueError:   If recipe_id is missing.
        RuntimeError: If no recipe with that ID exists or deletion fails.
    """
    recipe = _get_recipe_or_raise(recipe_id)

    session = validate_session(login_id)
    if session.user_id != recipe.user_id:
        raise PermissionError("You can only delete your own recipes.")

    rows_deleted = Recipe.delete(recipe_id)
    if not rows_deleted:
        raise RuntimeError(f"Failed to delete recipe with recipe_id={recipe_id}.")

    return True


# ---------------------------------------------------------------------------
# Ingredients
# ---------------------------------------------------------------------------

def add_ingredient_to_recipe(
    login_id: int,
    recipe_id: int,
    ingredient_id: int,
    quantity: float = None,
    unit: str = None,
) -> RecipeIngredient:
    """
    Links an existing ingredient to a recipe with an optional quantity and unit.

    Args:
        login_id:      The ID for the current login session
        recipe_id:     The ID of the recipe.
        ingredient_id: The ID of the ingredient to add.
        quantity:      Optional amount of the ingredient.
        unit:          Optional unit of measurement.

    Returns:
        The newly created RecipeIngredient instance.

    Raises:
        ValueError:   If recipe_id or ingredient_id is missing.
        RuntimeError: If the recipe or ingredient does not exist, or if the
                      ingredient is already on the recipe.
    """

    if (recipe_id is None):
        raise ValueError("recipe_id is required.")
    if ingredient_id is None:
        raise ValueError("ingredient_id is required.")

    recipe = _get_recipe_or_raise(recipe_id)

    session = validate_session(login_id)
    if session.user_id != recipe.user_id:
        raise PermissionError("You can only modify your own recipes.")

    ingredient = Ingredient.get(ingredient_id)
    if not ingredient:
        raise RuntimeError(f"No ingredient found with ingredient_id={ingredient_id}.")

    existing = RecipeIngredient.query(recipe_id=recipe_id, ingredient_id=ingredient_id)
    if existing:
        raise RuntimeError(
            f"Ingredient {ingredient_id} is already on recipe {recipe_id}."
        )

    recipe_ingredient = RecipeIngredient(
        recipe_id=recipe_id,
        ingredient_id=ingredient_id,
        quantity=quantity,
        unit=unit,
    )

    recipe_ingredient.save()
    return recipe_ingredient


def remove_ingredient_from_recipe(login_id: int, recipe_id: int, ingredient_id: int) -> bool:
    """
    Removes an ingredient from a recipe.

    Args:
        login_id:      The ID for the current login session
        recipe_id:     The ID of the recipe.
        ingredient_id: The ID of the ingredient to remove.

    Returns:
        True if successfully removed.

    Raises:
        ValueError:   If either ID is missing.
        RuntimeError: If the ingredient is not on the recipe.
    """
    if recipe_id is None:
        raise ValueError("recipe_id is required.")
    if ingredient_id is None:
        raise ValueError("ingredient_id is required.")

    recipe = _get_recipe_or_raise(recipe_id)

    session = validate_session(login_id)
    if session.user_id != recipe.user_id:
        raise PermissionError("You can only modify your own recipes.")

    existing = RecipeIngredient.query(recipe_id=recipe_id, ingredient_id=ingredient_id)
    if not existing:
        raise RuntimeError(
            f"Ingredient {ingredient_id} is not on recipe {recipe_id}."
        )

    # RecipeIngredient has a composite PK so we delete via the instance
    record = existing[0]

    # TODO - Needs to delete the composite ID (recipe_id, ingredient_id),
    # but Base.delete() does not support that yet
    # RecipeIngredient.delete(record.ingredient_id)
    # return True

    RecipeIngredient.delete(
        ingredient_id=record.ingredient_id,
        recipe_id=record.recipe_id
    )
    return True

# ---------------------------------------------------------------------------
# Hashtags
# ---------------------------------------------------------------------------

def tag_recipe(login_id: int, recipe_id: int, tag_text: str) -> RecipeHashtag:
    """
    Tags a recipe with a hashtag. Creates the Hashtag if it doesn't exist yet,
    then links it to the recipe via RecipeHashtag.

    Args:
        login_id:  The ID for the current login session
        recipe_id: The ID of the recipe to tag.
        tag_text:  The hashtag text (e.g. 'vegan', 'quick').

    Returns:
        The newly created RecipeHashtag instance.

    Raises:
        ValueError:   If recipe_id or tag_text is missing.
        RuntimeError: If the recipe does not exist or the tag is already applied.
    """

    if recipe_id is None:
        raise ValueError("recipe_id is required.")
    if tag_text is None:
        raise ValueError("tag_text cannot be empty.")

    recipe = _get_recipe_or_raise(recipe_id)

    session = validate_session(login_id)
    if session.user_id != recipe.user_id:
        raise PermissionError("You can only tag your own recipes.")

    tag_text = tag_text.strip().lower() if tag_text else ""
    if not tag_text:
        raise ValueError("tag_text cannot be empty.")

    # Find or create the Hashtag
    matches = Hashtag.query(tag_text=tag_text)
    if matches:
        hashtag = matches[0]
    else:
        hashtag = Hashtag(tag_text=tag_text, created_at=datetime.now())
        hashtag.save()

    # Guard against duplicate tagging
    existing = RecipeHashtag.query(recipe_id=recipe_id, hashtag_id=hashtag.hashtag_id)
    if existing:
        raise RuntimeError(
            f"Recipe {recipe_id} is already tagged with '{tag_text}'."
        )

    recipe_hashtag = RecipeHashtag(
        recipe_id=recipe_id,
        hashtag_id=hashtag.hashtag_id,
    )

    recipe_hashtag.save()
    return recipe_hashtag