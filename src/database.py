"""
database.py - All interactions with the Braintraining database
Author: Rinit
"""

import bcrypt
import mysql.connector
from contextlib import contextmanager

try:
    from db_config import DB_CONFIG  # local file, not committed (see db_config_example.py)
except ImportError:
    raise SystemExit("Missing db_config.py: copy db_config_example.py to db_config.py and fill it in.")


def open_connection():
    return mysql.connector.connect(**DB_CONFIG)


def get_or_create_user(cursor, username):
    cursor.execute("SELECT id FROM users WHERE username = %s", (username,))
    row = cursor.fetchone()
    if row:
        return row[0]
    cursor.execute("INSERT INTO users (username) VALUES (%s)", (username,))
    return cursor.lastrowid


def get_exercise_id(cursor, exercise_code):
    """Return the id of the exercise from its code (ex: 'GEO01')."""
    cursor.execute("SELECT id FROM exercises WHERE code = %s", (exercise_code,))
    row = cursor.fetchone()
    if row is None:
        raise ValueError(f"Unknown exercise: {exercise_code}")
    return row[0]


@contextmanager
def transaction(dictionary=False):
    """Give a cursor: commit if everything went well, rollback on error, always close."""
    connection = open_connection()
    try:
        cursor = connection.cursor(dictionary=dictionary)
        yield cursor
        connection.commit()
    except Exception:
        connection.rollback()
        raise
    finally:
        connection.close()


def insert_result(username, exercise_code, duration_s, nb_trials, nb_ok, date_hour=None):
    with transaction() as cursor:
        user_id = get_or_create_user(cursor, username)
        exercise_id = get_exercise_id(cursor, exercise_code)
        if date_hour is not None:
            cursor.execute(
                "INSERT INTO results (date_hour, duration, nb_trials, nb_ok, user_id, exercise_id) "
                "VALUES (%s, %s, %s, %s, %s, %s)",
                (date_hour, duration_s, nb_trials, nb_ok, user_id, exercise_id),
            )
        else:
            cursor.execute(
                "INSERT INTO results (duration, nb_trials, nb_ok, user_id, exercise_id) "
                "VALUES (%s, %s, %s, %s, %s)",
                (duration_s, nb_trials, nb_ok, user_id, exercise_id),
            )


def delete_result(result_id):
    """Delete a result by its id."""
    with transaction() as cursor:
        cursor.execute("DELETE FROM results WHERE id = %s", (result_id,))


def update_result(result_id, duration_s, nb_trials, nb_ok):
    """Update duration, nb_trials, and nb_ok for a given result id."""
    with transaction() as cursor:
        cursor.execute(
            "UPDATE results SET duration = %s, nb_trials = %s, nb_ok = %s WHERE id = %s",
            (duration_s, nb_trials, nb_ok, result_id),
        )


def build_filters(username=None, exercise_code=None, date_start=None, date_end=None, exact_username=False):
    """Return the FROM/JOIN/WHERE part of the results query and its params."""
    query = (
        " FROM results r "
        "JOIN users u ON u.id = r.user_id "
        "JOIN exercises e ON e.id = r.exercise_id "
        "WHERE 1 = 1"
    )
    params = []
    if username:
        if exact_username:
            query += " AND u.username = %s"
            params.append(username)
        else:
            query += " AND u.username LIKE %s"
            params.append(f"%{username}%")
    if exercise_code:
        query += " AND e.code LIKE %s"
        params.append(f"%{exercise_code}%")
    if date_start:
        query += " AND DATE(r.date_hour) >= %s"
        params.append(date_start)
    if date_end:
        query += " AND DATE(r.date_hour) <= %s"
        params.append(date_end)
    return query, params


def get_results(username=None, exercise_code=None, date_start=None, date_end=None, limit=None, offset=0, exact_username=False):
    """Return the filtered results. With limit, return only one page (LIMIT/OFFSET)."""
    filters, params = build_filters(username, exercise_code, date_start, date_end, exact_username=exact_username)
    query = (
        "SELECT r.id, u.username, e.code AS exercise, r.date_hour, r.duration, r.nb_trials, r.nb_ok"
        + filters
        + " ORDER BY r.date_hour DESC"
    )
    if limit is not None:
        query += " LIMIT %s OFFSET %s"
        params += [limit, offset]

    with transaction(dictionary=True) as cursor:
        cursor.execute(query, params)
        return cursor.fetchall()


def get_totals(username=None, exercise_code=None, date_start=None, date_end=None, exact_username=False):
    """Return totals of the filtered results: nb_lines, duration, nb_trials, nb_ok.
    nb_lines is also used to compute the number of pages."""
    filters, params = build_filters(username, exercise_code, date_start, date_end, exact_username=exact_username)
    query = (
        "SELECT COUNT(*) AS nb_lines, "
        "CAST(COALESCE(SUM(r.duration), 0) AS UNSIGNED) AS duration, "
        "CAST(COALESCE(SUM(r.nb_trials), 0) AS UNSIGNED) AS nb_trials, "
        "CAST(COALESCE(SUM(r.nb_ok), 0) AS UNSIGNED) AS nb_ok"
        + filters
    )

    with transaction(dictionary=True) as cursor:
        cursor.execute(query, params)
        return cursor.fetchone()


def get_exercise_codes():
    """Return the list of all exercise codes (for the filter)."""
    with transaction() as cursor:
        cursor.execute("SELECT code FROM exercises ORDER BY code")
        return [row[0] for row in cursor.fetchall()]


def format_duration(duration_s):
    """Convert seconds to 'm:ss' for display (ex: 127 -> '2:07')."""
    return f"{duration_s // 60}:{duration_s % 60:02d}"


# -----------------------------------------------------
# Users: password hashing, authentication and CRUD
# level: 1 = student, 2 = teacher
# -----------------------------------------------------

LEVEL_STUDENT = 1
LEVEL_TEACHER = 2


def hash_password(password):
    """Return the bcrypt hash of the password (str, stored in users.password_hash).
    No salt of our own: bcrypt puts its salt inside the hash, so no extra column is needed."""
    return bcrypt.hashpw(password.encode("utf-8"), bcrypt.gensalt()).decode("utf-8")


def check_password(password, password_hash):
    """Return True if the password matches the bcrypt hash."""
    if not password_hash:
        return False
    return bcrypt.checkpw(password.encode("utf-8"), password_hash.encode("utf-8"))


def authenticate(username, password):
    """Return the user {id, username, level} if username/password are correct, else None.
    A user without password (created by an exercise before login existed) cannot log in."""
    with transaction(dictionary=True) as cursor:
        cursor.execute(
            "SELECT id, username, password_hash, level FROM users WHERE username = %s",
            (username,),
        )
        user = cursor.fetchone()
    if user is None or not check_password(password, user["password_hash"]):
        return None
    del user["password_hash"]
    return user


def create_user(username, password, level=LEVEL_STUDENT):
    """Create a user with a hashed password and return its id.
    Raise mysql.connector.IntegrityError if the username already exists."""
    with transaction() as cursor:
        cursor.execute(
            "INSERT INTO users (username, password_hash, level) VALUES (%s, %s, %s)",
            (username, hash_password(password), level),
        )
        return cursor.lastrowid


def get_user(user_id):
    """Return the user {id, username, level} or None (never the hash)."""
    with transaction(dictionary=True) as cursor:
        cursor.execute("SELECT id, username, level FROM users WHERE id = %s", (user_id,))
        return cursor.fetchone()


def get_users():
    """Return all users {id, username, level} ordered by username (never the hash)."""
    with transaction(dictionary=True) as cursor:
        cursor.execute("SELECT id, username, level FROM users ORDER BY username")
        return cursor.fetchall()


def update_user(user_id, username, level):
    """Update the username and level of a user."""
    with transaction() as cursor:
        cursor.execute(
            "UPDATE users SET username = %s, level = %s WHERE id = %s",
            (username, level, user_id),
        )


def update_password(user_id, new_password):
    """Replace the password of a user (stored hashed)."""
    with transaction() as cursor:
        cursor.execute(
            "UPDATE users SET password_hash = %s WHERE id = %s",
            (hash_password(new_password), user_id),
        )


def delete_user(user_id):
    """Delete a user. Their results are deleted too (ON DELETE CASCADE)."""
    with transaction() as cursor:
        cursor.execute("DELETE FROM users WHERE id = %s", (user_id,))