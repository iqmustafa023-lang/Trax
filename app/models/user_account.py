"""UserAccount: accounts and linked chess handles.

OWNER: Nahel.      Stories: US-08 (register / log in), US-06 (link handles)

TODO for Nahel: write these functions. Passwords must be HASHED before saving
(NFR-03) - never store or print the real password. The `users` and
`linked_handles` tables already exist (see app/database.py).

Hashing: use the `bcrypt` package (already in requirements.txt):
    bcrypt.hashpw(password.encode(), bcrypt.gensalt()).decode()   -> text to save
    bcrypt.checkpw(password.encode(), saved_hash.encode())         -> True / False
"""


def create_user(email, password):
    """Create an account. Returns the new user as a dict (without the password).

    Raise ValueError("Email already registered") if the email is taken.
    """
    raise NotImplementedError("TODO (Nahel): write create_user")


def find_user_by_email(email):
    """Return the user as a dict, or None if there is no such email."""
    raise NotImplementedError("TODO (Nahel): write find_user_by_email")


def check_password(email, password):
    """Return True if the email exists and the password matches, otherwise False."""
    raise NotImplementedError("TODO (Nahel): write check_password")


def link_handle(user_id, platform, username):
    """Save a chess handle (e.g. platform "lichess", username "alice") to the user."""
    raise NotImplementedError("TODO (Nahel): write link_handle")


def unlink_handle(user_id, platform, username):
    """Remove a linked handle."""
    raise NotImplementedError("TODO (Nahel): write unlink_handle")


def find_handles(user_id):
    """Return the user's linked handles as a list of dicts."""
    raise NotImplementedError("TODO (Nahel): write find_handles")
