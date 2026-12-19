from db import queries
from db.database import get_connection


def register_user(telegram_id: int, first_name: str) -> None:
    """Регистрирует пользователя; если он уже есть — обновляет имя."""
    conn = get_connection()
    try:
        conn.execute(queries.INSERT_USER, (telegram_id, first_name))
        conn.execute(queries.UPDATE_USER_NAME, (first_name, telegram_id))
        conn.commit()
    finally:
        conn.close()
