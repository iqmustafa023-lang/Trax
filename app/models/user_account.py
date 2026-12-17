"""UserAccount: accounts and linked chess handles.

OWNER: Nahel.      Stories: US-08 (register / log in), US-06 (link handles)

Passwords are HASHED before saving (NFR-03) - the real password is never stored
or printed. We use the `bcrypt` package:
    bcrypt.hashpw(password.encode(), bcrypt.gensalt()).decode()   -> text to save
    bcrypt.checkpw(password.encode(), saved_hash.encode())         -> True / False

A user is a dictionary WITHOUT the password:  {"id": 1, "email": "a@b.com", "created_at": "..."}
"""

import bcrypt

from app.database import get_connection, now_text


def find_user_by_email(email):
    """Return the user as a dict (no password), or None if there is no such email."""
    conn = get_connection()
    row = conn.execute(
        "SELECT id, email, created_at FROM users WHERE email = ?",
        (email.strip().lower(),),
    ).fetchone()
    conn.close()

    if row is None:
        return None
    return dict(row)


def create_user(email, password):
    """Create an account. Returns the new user as a dict (without the password).

    Raises ValueError("Email already registered") if the email is taken.
    """
    email = email.strip().lower()  # emails are stored in lowercase
    if find_user_by_email(email) is not None:
        raise ValueError("Email already registered")

    # Turn the password into a hash. The hash cannot be turned back into the password.
    password_hash = bcrypt.hashpw(password.encode(), bcrypt.gensalt()).decode()

    conn = get_connection()
    conn.execute(
        "INSERT INTO users (email, password_hash, created_at) VALUES (?, ?, ?)",
        (email, password_hash, now_text()),
    )
    conn.commit()
    conn.close()
    return find_user_by_email(email)


def check_password(email, password):
    """Return True if the email exists and the password matches, otherwise False."""
    conn = get_connection()
    row = conn.execute(
        "SELECT password_hash FROM users WHERE email = ?",
        (email.strip().lower(),),
    ).fetchone()
    conn.close()

    if row is None:
        return False
    return bcrypt.checkpw(password.encode(), row["password_hash"].encode())


def link_handle(user_id, platform, username):
    """Save a chess handle (e.g. platform "lichess", username "alice") to the user."""
    username = username.strip().lower()
    conn = get_connection()
    existing = conn.execute(
        "SELECT id FROM linked_handles WHERE user_id = ? AND platform = ? AND username = ?",
        (user_id, platform, username),
    ).fetchone()

    if existing is None:  # linking the same handle twice does nothing
        conn.execute(
            "INSERT INTO linked_handles (user_id, platform, username) VALUES (?, ?, ?)",
            (user_id, platform, username),
        )
        conn.commit()
    conn.close()


def unlink_handle(user_id, platform, username):
    """Remove a linked handle."""
    conn = get_connection()
    conn.execute(
        "DELETE FROM linked_handles WHERE user_id = ? AND platform = ? AND username = ?",
        (user_id, platform, username.strip().lower()),
    )
    conn.commit()
    conn.close()


def find_handles(user_id):
    """Return the user's linked handles as a list of dicts."""
    conn = get_connection()
    rows = conn.execute(
        "SELECT platform, username FROM linked_handles WHERE user_id = ? ORDER BY id",
        (user_id,),
    ).fetchall()
    conn.close()
    return [dict(row) for row in rows]
