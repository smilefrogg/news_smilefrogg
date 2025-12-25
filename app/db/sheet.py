"""Инициализация SQLite БД и таблиц"""
import sqlite3
from pathlib import Path


SCHEMA = '''
PRAGMA foreign_keys = ON;

CREATE TABLE IF NOT EXISTS users (
id INTEGER PRIMARY KEY AUTOINCREMENT,
tg_id INTEGER UNIQUE NOT NULL,
first_name TEXT,
username TEXT,
created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

CREATE TABLE IF NOT EXISTS interests (
id INTEGER PRIMARY KEY AUTOINCREMENT,
name TEXT UNIQUE NOT NULL
);

CREATE TABLE IF NOT EXISTS user_interests (
user_id INTEGER NOT NULL,
interest_id INTEGER NOT NULL,
PRIMARY KEY (user_id, interest_id),
FOREIGN KEY (user_id) REFERENCES users(id) ON DELETE CASCADE,
FOREIGN KEY (interest_id) REFERENCES interests(id) ON DELETE CASCADE
);
'''

DEFAULT_INTERESTS = [
    'Россия', 'Мир', 'Бывший СССР', 'Экономика', 'Силовые структуры', 'Наука и техника',
    'Культура', 'Спорт', 'Интернет и СМИ', 'Ценности', 'Путешествия', 'Из жизни'
]


def init_db(db_path: str = './app/db/data.db'):
    db_file = Path(db_path)
    db_file.parent.mkdir(parents=True, exist_ok=True)
    conn = sqlite3.connect(db_path)
    cur = conn.cursor()
    cur.executescript(SCHEMA)
    cur.execute('SELECT COUNT(*) FROM interests')
    cnt = cur.fetchone()[0]
    if cnt == 0:
        for name in DEFAULT_INTERESTS:
            cur.execute('INSERT OR IGNORE INTO interests (name) VALUES (?)', (name,))
    conn.commit()
    conn.close()