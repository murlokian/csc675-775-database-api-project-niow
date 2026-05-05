"""
services.py
Defines the public API of your database. Contains business logic and service methods
that orchestrate interactions between models. All database access must occur through
this layer; application code should never interact directly with models or SQL.
"""

from models.models import *
from datetime import datetime
import bcrypt
import re

# ---------------------------------------------------------------------------
# Validation helpers (private to this module)
# ---------------------------------------------------------------------------

def _validate_email(email: str) -> bool:
    pattern = r"^[\w\.-]+@[\w\.-]+\.\w{2,}$"
    return bool(re.match(pattern, email))

def _validate_password(password: str) -> bool:
    """Minimum 8 chars, at least one digit and one letter."""
    return (
        len(password) >= 8
        and any(c.isdigit() for c in password)
        and any(c.isalpha() for c in password)
    )

def _hash_password(plain: str) -> str:
    return bcrypt.hashpw(plain.encode("utf-8"), bcrypt.gensalt()).decode("utf-8")

# ---------------------------------------------------------------------------
# Public API
# ---------------------------------------------------------------------------

def create_user(
    username: str,
    email: str,
    password: str,
    first_name: str,
    last_name: str,
    display_name: str = None,
    profile_image_url: str = None,
) -> User:
    """
    Creates a new user and persists it to the database.

    Args:
        username:          Unique login handle.
        email:             Unique email address.
        password:          Plain-text password (hashed before storage).
        first_name:        User's first name.
        last_name:         User's last name.
        display_name:      Optional public display name.
        profile_image_url: Optional URL to a profile picture.

    Returns:
        The newly created User instance (with user_id populated).

    Raises:
        ValueError:  On invalid or missing input.
        RuntimeError: On duplicate username/email or other DB errors.
    """

    # --- Input validation ---
    username = username.strip()
    email = email.strip().lower()
    first_name = first_name.strip()
    last_name = last_name.strip()

    if not username:
        raise ValueError("Username cannot be empty.")
    if not _validate_email(email):
        raise ValueError(f"Invalid email address: {email!r}")
    if not _validate_password(password):
        raise ValueError(
            "Password must be at least 8 characters and contain "
            "at least one letter and one digit."
        )
    if not first_name or not last_name:
        raise ValueError("First name and last name are required.")

    # --- Duplicate check (cheap read before the write) ---
    existing = User.query(username=username)
    if existing:
        raise RuntimeError(f"Username {username!r} is already taken.")

    existing = User.query(email=email)
    if existing:
        raise RuntimeError(f"Email {email!r} is already registered.")

    # --- Persist ---
    user = User(
        username=username,
        email=email,
        password=_hash_password(password),  # never store plain text
        first_name=first_name,
        last_name=last_name,
        display_name=display_name or username,  # sensible default
        profile_image_url=profile_image_url,
        created_at=datetime.utcnow(),  # UTC, not local time
    )

    user.save()
    return user

# def create_recipe_for_user(user_id, items):
#     """
#     Creates an order for an existing user.
#
#     items is expected to be a list of dictionaries:
#     [
#         {"product_name": "Keyboard", "quantity": 1, "price": 99.99},
#         {"product_name": "Mouse", "quantity": 2, "price": 29.99}
#     ]
#     """
#     recipe = Recipe(
#         user_id=user_id,
#         status="CREATED",
#         created_at=now()
#     )
#     recipe.save()
#
#     for item in items:
#         OrderItem(
#             order_id=order.id,
#             product_name=item["product_name"],
#             quantity=item["quantity"],
#             price=item["price"]
#         ).save()
#
#     return order


# def get_user_orders(user_id):
#     """
#     Retrieves all orders for a given user using ORM relationships.
#     """
#     user = User.get(id=user_id)
#     return user.orders
#
#
# def get_order_details(order_id):
#     """
#     Retrieves an order and all its items using backreferences.
#     """
#     order = Order.get(id=order_id)
#     return {
#         "order_id": order.id,
#         "status": order.status,
#         "items": order.items
#     }