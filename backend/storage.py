import logging

import psycopg
from psycopg.rows import dict_row

from config import DATABASE_URL, NEON_DATABASE_URL


logger = logging.getLogger(__name__)
_USER_COLUMNS = "id, name, email, password_hash AS password"


def _connect(database_url):
    return psycopg.connect(database_url, row_factory=dict_row)


def _initialize_database(database_url):
    with _connect(database_url) as connection:
        connection.execute(
            """
            CREATE TABLE IF NOT EXISTS users (
                id TEXT PRIMARY KEY,
                name TEXT NOT NULL,
                email TEXT NOT NULL UNIQUE,
                password_hash BYTEA NOT NULL
            )
            """
        )


def initialize_database():
    if NEON_DATABASE_URL and NEON_DATABASE_URL == DATABASE_URL:
        raise RuntimeError("NEON_DATABASE_URL must be different from DATABASE_URL")

    _initialize_database(DATABASE_URL)
    if NEON_DATABASE_URL:
        _initialize_database(NEON_DATABASE_URL)


def _insert_user(database_url, user):
    with _connect(database_url) as connection:
        created = connection.execute(
            """
            INSERT INTO users (id, name, email, password_hash)
            VALUES (%(id)s, %(name)s, %(email)s, %(password)s)
            ON CONFLICT (email) DO NOTHING
            RETURNING id
            """,
            user,
        ).fetchone()
    return created is not None


def _delete_user(database_url, user_id):
    with _connect(database_url) as connection:
        connection.execute("DELETE FROM users WHERE id = %s", (user_id,))


def create_user(user):
    if not _insert_user(DATABASE_URL, user):
        return False
    if not NEON_DATABASE_URL:
        return True

    try:
        neon_created = _insert_user(NEON_DATABASE_URL, user)
    except psycopg.Error:
        try:
            _delete_user(DATABASE_URL, user["id"])
        except psycopg.Error:
            logger.exception(
                "Could not roll back local user after Neon registration failed"
            )
        raise

    if not neon_created:
        _delete_user(DATABASE_URL, user["id"])
        return False
    return True


def get_user_by_email(email):
    with _connect(DATABASE_URL) as connection:
        return connection.execute(
            f"SELECT {_USER_COLUMNS} FROM users WHERE email = %s",
            (email,),
        ).fetchone()


def get_user_by_id(user_id):
    with _connect(DATABASE_URL) as connection:
        return connection.execute(
            f"SELECT {_USER_COLUMNS} FROM users WHERE id = %s",
            (user_id,),
        ).fetchone()


def list_users():
    with _connect(DATABASE_URL) as connection:
        return connection.execute(
            "SELECT id, name, email FROM users ORDER BY name, email"
        ).fetchall()
