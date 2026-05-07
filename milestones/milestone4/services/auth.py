"""
auth.py
=======
Api calls for authentication and login
    create_user()
    login_user()
    logout_user()
    get_user()
    delete_user()
"""

from models.models import User, Login, Account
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

def _check_password(plain: str, hashed: str) -> bool:
    return bcrypt.checkpw(plain.encode("utf-8"), hashed.encode("utf-8"))

def validate_session(login_id: int) -> Login:
    """
    Validates that a login_id corresponds to an active session.

    Returns:
        The active Login instance.

    Raises:
        ValueError:   If login_id is missing.
        RuntimeError: If the session is not found or inactive.
    """
    if login_id is None:
        raise ValueError("login_id is required.")

    matches = Login.query(login_id=login_id, is_active=1)
    if not matches:
        raise RuntimeError(f"No active session found with login_id={login_id}.")

    return matches[0]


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
        created_at=datetime.now()
    )

    user.save()

    account = Account(
        user_id=user.user_id,
        created_at=datetime.now(),
    )
    account.save()

    return user


def login_user(username: str, password: str) -> Login:
    """
    Validates credentials and opens a new session for the user.

    Args:
        username: The user's login handle.
        password: Plain-text password to verify against the stored hash.

    Returns:
        The newly created Login instance (with login_id populated).

    Raises:
        ValueError:  On missing input.
        RuntimeError: If credentials are invalid or no account exists for the user.
    """

    if not username or not password:
        raise ValueError("Username and password are required.")

    username = username.strip()

    # --- Verify user exists ---
    matches = User.query(username=username)
    if not matches:
        raise RuntimeError("Invalid username or password.")

    user = matches[0]

    # --- Verify password ---
    if not _check_password(password, user.password):
        raise RuntimeError("Invalid username or password.")

    # --- Fetch the associated account ---
    accounts = Account.query(user_id=user.user_id)
    if not accounts:
        raise RuntimeError(f"No account found for user {username!r}.")

    account = accounts[0]

    # --- Deactivate any existing active sessions ---
    # TODO - Ideally this would be implemented with trigger in database
    active_sessions = Login.query(user_id=user.user_id, is_active=1)
    for session in active_sessions:
        session.is_active = False
        session.save()

    # --- Create new session ---
    login = Login(
        user_id=user.user_id,
        account_id=account.account_id,
        logged_in_at=datetime.now(),
        is_active=True,
    )

    login.save()
    return login


def logout_user(login_id: int) -> bool:
    """
    Closes an active session by marking it inactive.

    Args:
        login_id: The ID of the Login session to close.

    Returns:
        True if the session was successfully closed.

    Raises:
        ValueError:  If login_id is missing.
        RuntimeError: If no active session with that ID exists.
    """
    if login_id is None:
        raise ValueError("login_id is required.")

    matches = Login.query(login_id=login_id, is_active=1)
    if not matches:
        raise RuntimeError(f"No active session found with login_id={login_id}.")

    session = matches[0]
    session.is_active = False
    session.save()

    return True


# TODO - Do not expose password in API
def get_user(user_id: int) -> User:
    """
    Retrieves a user by their primary key.

    Args:
        user_id: The user's integer ID.

    Returns:
        The matching User instance.

    Raises:
        ValueError:  If user_id is missing.
        RuntimeError: If no user with that ID exists.
    """
    if user_id is None:
        raise ValueError("user_id is required.")

    user = User.get(user_id)
    if not user:
        raise RuntimeError(f"No user found with user_id={user_id}.")

    user.password = None
    return user


def delete_user(login_id: int, user_id: int) -> bool:
    """
    Permanently deletes a user and all cascading records (handled at the DB level).

    Args:
        login_id: The active session ID of the requesting user.
        user_id: The ID of the user to delete.

    Returns:
        True if the user was successfully deleted.

    Raises:
        ValueError:  If user_id is missing.
        RuntimeError: If no user with that ID exists, or deletion fails.
    """
    if login_id is None:
        raise ValueError("login_id is required.")

    if user_id is None:
        raise ValueError("user_id is required.")

    session = validate_session(login_id)

    if session.user_id != user_id:
        raise PermissionError("You can only delete your own account.")

    # Confirm the user exists before attempting deletion
    user = User.get(user_id)
    if not user:
        raise RuntimeError(f"No user found with user_id={user_id}.")

    rows_deleted = User.delete(user_id)
    if not rows_deleted:
        raise RuntimeError(f"Failed to delete user with user_id={user_id}.")

    return True