import sqlite3
from typing import List, Optional, Tuple
from config import DATABASE_PATH


def _conn():
    return sqlite3.connect(DATABASE_PATH)


# USERS
def create_or_get_user(tg_id: int, first_name: str = None, username: str = None) -> int:
    conn = _conn()
    cur = conn.cursor()
    cur.execute('SELECT id FROM users WHERE tg_id = ?', (tg_id,))
    row = cur.fetchone()
    if row:
        user_id = row[0]
    else:
        cur.execute(
            'INSERT INTO users (tg_id, first_name, username) VALUES (?, ?, ?)',
            (tg_id, first_name, username)
        )
        user_id = cur.lastrowid
        conn.commit()
    conn.close()
    return user_id


def get_user_by_tg(tg_id: int) -> Optional[Tuple]:
    conn = _conn()
    cur = conn.cursor()
    cur.execute('SELECT id, tg_id, first_name, username FROM users WHERE tg_id = ?', (tg_id,))
    row = cur.fetchone()
    conn.close()
    return row


# INTERESTS
def list_all_interests() -> List[Tuple[int, str]]:
    conn = _conn()
    cur = conn.cursor()
    cur.execute('SELECT id, name FROM interests ORDER BY id')
    rows = cur.fetchall()
    conn.close()
    return rows


def get_interest_by_name(name: str) -> Optional[Tuple[int, str]]:
    conn = _conn()
    cur = conn.cursor()
    cur.execute('SELECT id, name FROM interests WHERE name = ?', (name,))
    row = cur.fetchone()
    conn.close()
    return row


# USER INTERESTS
def set_user_interests(user_id: int, interest_ids: List[int]):
    conn = _conn()
    cur = conn.cursor()
    # Удалить старые
    cur.execute('DELETE FROM user_interests WHERE user_id = ?', (user_id,))
    # Вставить новые (до 3)
    for iid in interest_ids[:3]:
        cur.execute(
            'INSERT OR IGNORE INTO user_interests (user_id, interest_id) VALUES (?, ?)',
            (user_id, iid)
        )
    conn.commit()
    conn.close()


def get_user_interests(user_id: int) -> List[Tuple[int, str]]:
    conn = _conn()
    cur = conn.cursor()
    cur.execute('''
SELECT i.id, i.name FROM interests i
JOIN user_interests ui ON i.id = ui.interest_id
WHERE ui.user_id = ?
ORDER BY i.id
        ''', (user_id,))
    rows = cur.fetchall()
    conn.close()
    return rows


def get_users_with_interests() -> List[Tuple[int, str]]:
    conn = _conn()
    cur = conn.cursor()
    cur.execute('''
SELECT u.tg_id, GROUP_CONCAT(i.name, ',') as interests
FROM users u
LEFT JOIN user_interests ui ON u.id = ui.user_id
LEFT JOIN interests i ON ui.interest_id = i.id
GROUP BY u.id
HAVING interests IS NOT NULL
    ''')
    rows = cur.fetchall()
    conn.close()
    return rows
    