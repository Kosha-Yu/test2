
CREATE_USERS_TABLE = """
CREATE TABLE IF NOT EXISTS users (
    id          INTEGER PRIMARY KEY AUTOINCREMENT,
    telegram_id INTEGER NOT NULL UNIQUE,
    first_name  TEXT    NOT NULL
)
"""

CREATE_TASKS_TABLE = """
CREATE TABLE IF NOT EXISTS tasks (
    id      INTEGER PRIMARY KEY AUTOINCREMENT,
    user_id INTEGER NOT NULL,
    title   TEXT    NOT NULL,
    is_done INTEGER NOT NULL DEFAULT 0,
    FOREIGN KEY (user_id) REFERENCES users (id) ON DELETE CASCADE
)
"""

INSERT_USER = """
INSERT OR IGNORE INTO users (telegram_id, first_name)
VALUES (?, ?)
"""

UPDATE_USER_NAME = """
UPDATE users SET first_name = ? WHERE telegram_id = ?
"""

INSERT_TASK = """
INSERT INTO tasks (user_id, title)
SELECT id, ? FROM users WHERE telegram_id = ?
"""

SELECT_USER_TASKS = """
SELECT tasks.id, tasks.title, tasks.is_done
FROM tasks
INNER JOIN users ON tasks.user_id = users.id
WHERE users.telegram_id = ?
ORDER BY tasks.id
"""

SELECT_TASK_ID_BY_NUMBER = """
SELECT tasks.id
FROM tasks
INNER JOIN users ON tasks.user_id = users.id
WHERE users.telegram_id = ?
ORDER BY tasks.id
LIMIT 1 OFFSET ?
"""

MARK_TASK_DONE = """
UPDATE tasks
SET is_done = 1
WHERE id = ?
  AND user_id = (SELECT id FROM users WHERE telegram_id = ?)
"""

DELETE_TASK = """
DELETE FROM tasks
WHERE id = ?
  AND user_id = (SELECT id FROM users WHERE telegram_id = ?)
"""

SELECT_STATS = """
SELECT tasks.is_done, COUNT(*) AS cnt
FROM tasks
INNER JOIN users ON tasks.user_id = users.id
WHERE users.telegram_id = ?
GROUP BY tasks.is_done
"""
