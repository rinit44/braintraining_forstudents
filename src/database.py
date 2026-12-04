"""
database.py - All interactions with the Braintraining database
Author: Rinit
"""

import mysql.connector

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


def insert_result(username, exercise_code, duration_s, nb_trials, nb_ok):
    connection = open_connection()
    try:
        cursor = connection.cursor()
        user_id = get_or_create_user(cursor, username)
        exercise_id = get_exercise_id(cursor, exercise_code)
        cursor.execute(
            "INSERT INTO results (duration, nb_trials, nb_ok, user_id, exercise_id) "
            "VALUES (%s, %s, %s, %s, %s)",
            (duration_s, nb_trials, nb_ok, user_id, exercise_id),
        )
        connection.commit()
    except Exception:
        connection.rollback()
        raise
    finally:
        connection.close()


def delete_result(result_id):
    """Delete a result by its id."""
    connection = open_connection()
    try:
        cursor = connection.cursor()
        cursor.execute("DELETE FROM results WHERE id = %s", (result_id,))
        connection.commit()
    except Exception:
        connection.rollback()
        raise
    finally:
        connection.close()


def update_result(result_id, duration_s, nb_trials, nb_ok):
    """Update duration, nb_trials, and nb_ok for a given result id."""
    connection = open_connection()
    try:
        cursor = connection.cursor()
        cursor.execute(
            "UPDATE results SET duration = %s, nb_trials = %s, nb_ok = %s WHERE id = %s",
            (duration_s, nb_trials, nb_ok, result_id),
        )
        connection.commit()
    except Exception:
        connection.rollback()
        raise
    finally:
        connection.close()


def build_filters(username=None, exercise_code=None, date_start=None, date_end=None):
    """Return the FROM/JOIN/WHERE part and its params, shared by results and totals."""
    query = (
        " FROM results r "
        "JOIN users u ON u.id = r.user_id "
        "JOIN exercises e ON e.id = r.exercise_id "
        "WHERE 1 = 1"
    )
    params = []
    if username:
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


def get_results(username=None, exercise_code=None, date_start=None, date_end=None, limit=None, offset=0):
    """Return the filtered results. With limit, return only one page (LIMIT/OFFSET)."""
    filters, params = build_filters(username, exercise_code, date_start, date_end)
    query = (
        "SELECT r.id, u.username, e.code AS exercise, r.date_hour, r.duration, r.nb_trials, r.nb_ok"
        + filters
        + " ORDER BY r.date_hour DESC"
    )
    if limit is not None:
        query += " LIMIT %s OFFSET %s"
        params += [limit, offset]

    connection = open_connection()
    try:
        cursor = connection.cursor(dictionary=True)
        cursor.execute(query, params)
        return cursor.fetchall()
    finally:
        connection.close()


def get_totals(username=None, exercise_code=None, date_start=None, date_end=None):
    """Return totals of the filtered results: nb_lines, duration, nb_trials, nb_ok.
    nb_lines is also used to compute the number of pages."""
    filters, params = build_filters(username, exercise_code, date_start, date_end)
    query = (
        "SELECT COUNT(*) AS nb_lines, "
        "CAST(COALESCE(SUM(r.duration), 0) AS UNSIGNED) AS duration, "
        "CAST(COALESCE(SUM(r.nb_trials), 0) AS UNSIGNED) AS nb_trials, "
        "CAST(COALESCE(SUM(r.nb_ok), 0) AS UNSIGNED) AS nb_ok"
        + filters
    )

    connection = open_connection()
    try:
        cursor = connection.cursor(dictionary=True)
        cursor.execute(query, params)
        return cursor.fetchone()
    finally:
        connection.close()


def get_usernames():
    """Return the list of all usernames (for the filter)."""
    connection = open_connection()
    try:
        cursor = connection.cursor()
        cursor.execute("SELECT username FROM users ORDER BY username")
        return [row[0] for row in cursor.fetchall()]
    finally:
        connection.close()


def get_exercise_codes():
    """Return the list of all exercise codes (for the filter)."""
    connection = open_connection()
    try:
        cursor = connection.cursor()
        cursor.execute("SELECT code FROM exercises ORDER BY code")
        return [row[0] for row in cursor.fetchall()]
    finally:
        connection.close()


def format_duration(duration_s):
    """Convert seconds to 'm:ss' for display (ex: 127 -> '2:07')."""
    return f"{duration_s // 60}:{duration_s % 60:02d}"