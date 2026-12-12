import psycopg
from psycopg.rows import dict_row

from config import DATABASE_URL


_USER_COLUMNS = "id, name, email, password_hash AS password"


def _connect():
    return psycopg.connect(DATABASE_URL, row_factory=dict_row)


def initialize_database():
    with _connect() as connection:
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


def create_user(user):
    with _connect() as connection:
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


def get_user_by_email(email):
    with _connect() as connection:
        return connection.execute(
            f"SELECT {_USER_COLUMNS} FROM users WHERE email = %s",
            (email,),
        ).fetchone()


def get_user_by_id(user_id):
    with _connect() as connection:
        return connection.execute(
            f"SELECT {_USER_COLUMNS} FROM users WHERE id = %s",
            (user_id,),
        ).fetchone()


def list_users():
    with _connect() as connection:
        return connection.execute(
            "SELECT id, name, email FROM users ORDER BY name, email"
        ).fetchall()
