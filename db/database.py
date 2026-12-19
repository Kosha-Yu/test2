import sqlite3

import config
from db import queries


def get_connection() -> sqlite3.Connection:
    conn = sqlite3.connect(config.DB_NAME)
    conn.execute("PRAGMA foreign_keys = ON")
    return conn


def init_db() -> None:
    conn = get_connection()
    try:
        conn.execute(queries.CREATE_USERS_TABLE)
        conn.execute(queries.CREATE_TASKS_TABLE)
        conn.commit()
    finally:
        conn.close()
