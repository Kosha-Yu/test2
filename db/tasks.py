from db import queries
from db.database import get_connection


def add_task(telegram_id: int, title: str) -> None:
    conn = get_connection()
    try:
        conn.execute(queries.INSERT_TASK, (title, telegram_id))
        conn.commit()
    finally:
        conn.close()


def get_tasks(telegram_id: int) -> list[tuple[int, str, int]]:
    """Возвращает [(id, title, is_done), ...] в порядке добавления."""
    conn = get_connection()
    try:
        return conn.execute(queries.SELECT_USER_TASKS, (telegram_id,)).fetchall()
    finally:
        conn.close()


def get_task_id_by_number(telegram_id: int, number: int) -> int | None:
    """Порядковый номер (с 1) -> id задачи в БД. None, если не найдена."""
    if number < 1:
        return None
    conn = get_connection()
    try:
        row = conn.execute(
            queries.SELECT_TASK_ID_BY_NUMBER, (telegram_id, number - 1)
        ).fetchone()
        return row[0] if row else None
    finally:
        conn.close()


def mark_done(telegram_id: int, task_id: int) -> bool:
    """True, если задача найдена, принадлежит пользователю и обновлена."""
    conn = get_connection()
    try:
        cur = conn.execute(queries.MARK_TASK_DONE, (task_id, telegram_id))
        conn.commit()
        return cur.rowcount > 0
    finally:
        conn.close()


def delete_task(telegram_id: int, task_id: int) -> bool:
    conn = get_connection()
    try:
        cur = conn.execute(queries.DELETE_TASK, (task_id, telegram_id))
        conn.commit()
        return cur.rowcount > 0
    finally:
        conn.close()


def get_stats(telegram_id: int) -> dict[str, int]:
    """Статистика через GROUP BY: всего / выполнено / не выполнено."""
    conn = get_connection()
    try:
        rows = conn.execute(queries.SELECT_STATS, (telegram_id,)).fetchall()
    finally:
        conn.close()

    counts = {is_done: cnt for is_done, cnt in rows}
    done = counts.get(1, 0)
    not_done = counts.get(0, 0)
    return {"total": done + not_done, "done": done, "not_done": not_done}
