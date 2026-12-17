"""UserAccount: accounts and linked chess handles.
OWNER: Nahel. Stories: US-08 (register / log in), US-06 (link handles)

Password must be HASHED before saving
(NFR-03) - never store or print the real password.
the 'user' and 'linked_handles' tables already exists (see app/database.py).

HASHING: use the 'bcrypt' package (already in requirements.txt)/:
   bcrypt.hashpw(password.encode(), bycrypt.gensalt()).decode()
   bcrypt.checkpw(password.encode(), saved_hash.encode())
   """
import sqlite3

import bcrypt

from app.database import get_connection, now_text


def create_user(email, password):
    """create an account. Return the new user as a dict (without the password).
    raise ValueError("Email already registered") if the email is taken.
    """

    email = email.strip().lower()

    if find_user_by_email(email) is not None:
        raise ValueError("Email already registered")

    password_hash = bcrypt.hashpw(
        password.encode(), bcrypt.gensalt()

    ).decode()

    conn = get_connection()
    try:
        conn.execute(
            "INSERT INTO users (email,password_hash, created_at) VALUES(?,?,?)",
            (email, password_hash, now_text())
        )
        conn.commit()
    except sqlite3.IntegrityError as error:
        raise ValueError("Email already registered") from error
    finally:
        conn.close()

    user = find_user_by_email(email)
    user.pop("password_hash")
    return user


def find_user_by_email(email):
    """return the user as a dict, or None if there is no such email"""

    conn = get_connection()
    try:
        row = conn.execute(
            "SELECT * FROM users WHERE email = ?",
            (email.strip().lower(),),
        ).fetchone()

    finally:
        conn.close()

    if row is None:
        return None
    return dict(row)


def check_password(email, password):
    """Return True if the email exists and passwords matches, otherwise False."""
    user = find_user_by_email(email)

    if user is None:
        return False

    try:
        return bcrypt.checkpw(
            password.encode(),
            user["password_hash"].encode(),


        )
    except ValueError:
        return False


def link_handle(user_id, platform, username):
    """save a chess handle (e.g. platform "lichess", username "alice") to the user."""
    conn = get_connection()
    try:
        conn.execute(
            """
            INSERT OR IGNORE INTO linked_handles
                (user_id, platform, username)
            VALUES (?,?,?)
            """,
            (user_id, platform, username.strip().lower()),
        )
        conn.commit()
    finally:
        conn.close()


def unlink_handle(user_id, platform, username):
    """remove a linked handle"""
    conn = get_connection()
    try:
        conn.execute(
            """
           DELETE FROM linked_handles
           WHERE user_id = ? AND platform = ? AND username = ? """,
            (user_id, platform, username.strip().lower()),

        )

        conn.commit()
    finally:
        conn.close()


def find_handles(user_id):
    """Return the user's linked handles as a list of dicts."""
    conn = get_connection()
    try:
        rows = conn.execute(
            "SELECT * FROM linked_handles WHERE user_id =?",
            (user_id,),
        ).fetchall()
    finally:
        conn.close()

    return [dict(row) for row in rows]
