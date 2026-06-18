# ============================================================
#   database.py — SQLite baza boshqaruvi
# ============================================================

import sqlite3
import logging
from config import DB_NAME

logger = logging.getLogger(__name__)


def get_conn():
    conn = sqlite3.connect(DB_NAME)
    conn.row_factory = sqlite3.Row
    return conn


def init_db():
    """Barcha jadvallarni yaratadi."""
    conn = get_conn()
    c = conn.cursor()

    # Foydalanuvchilar
    c.execute("""
        CREATE TABLE IF NOT EXISTS users (
            user_id     INTEGER PRIMARY KEY,
            username    TEXT,
            full_name   TEXT,
            joined_at   TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
            is_blocked  INTEGER DEFAULT 0
        )
    """)

    # Kinolar
    c.execute("""
        CREATE TABLE IF NOT EXISTS movies (
            id          INTEGER PRIMARY KEY AUTOINCREMENT,
            code        TEXT UNIQUE NOT NULL,
            title       TEXT NOT NULL,
            description TEXT,
            file_id     TEXT NOT NULL,
            file_type   TEXT DEFAULT 'video',
            added_by    INTEGER,
            views       INTEGER DEFAULT 0,
            added_at    TIMESTAMP DEFAULT CURRENT_TIMESTAMP
        )
    """)

    # Statistika (view logi)
    c.execute("""
        CREATE TABLE IF NOT EXISTS view_logs (
            id       INTEGER PRIMARY KEY AUTOINCREMENT,
            user_id  INTEGER,
            movie_id INTEGER,
            viewed_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
        )
    """)

    conn.commit()
    conn.close()
    logger.info("✅ Database initialized.")


# ── Foydalanuvchi ──────────────────────────────────────────

def add_user(user_id: int, username: str, full_name: str):
    conn = get_conn()
    conn.execute("""
        INSERT OR IGNORE INTO users (user_id, username, full_name)
        VALUES (?, ?, ?)
    """, (user_id, username, full_name))
    conn.commit()
    conn.close()


def get_all_users():
    conn = get_conn()
    rows = conn.execute(
        "SELECT user_id FROM users WHERE is_blocked = 0"
    ).fetchall()
    conn.close()
    return [r["user_id"] for r in rows]


def count_users():
    conn = get_conn()
    n = conn.execute("SELECT COUNT(*) as c FROM users").fetchone()["c"]
    conn.close()
    return n


def block_user(user_id: int):
    conn = get_conn()
    conn.execute("UPDATE users SET is_blocked=1 WHERE user_id=?", (user_id,))
    conn.commit()
    conn.close()


def unblock_user(user_id: int):
    conn = get_conn()
    conn.execute("UPDATE users SET is_blocked=0 WHERE user_id=?", (user_id,))
    conn.commit()
    conn.close()


# ── Kino ──────────────────────────────────────────────────

def add_movie(code, title, description, file_id, file_type, admin_id):
    conn = get_conn()
    try:
        conn.execute("""
            INSERT INTO movies (code, title, description, file_id, file_type, added_by)
            VALUES (?, ?, ?, ?, ?, ?)
        """, (code, title, description, file_id, file_type, admin_id))
        conn.commit()
        return True
    except sqlite3.IntegrityError:
        return False
    finally:
        conn.close()


def get_movie_by_code(code: str):
    conn = get_conn()
    row = conn.execute(
        "SELECT * FROM movies WHERE code = ?", (code,)
    ).fetchone()
    conn.close()
    return dict(row) if row else None


def delete_movie(code: str):
    conn = get_conn()
    conn.execute("DELETE FROM movies WHERE code = ?", (code,))
    conn.commit()
    conn.close()


def count_movies():
    conn = get_conn()
    n = conn.execute("SELECT COUNT(*) as c FROM movies").fetchone()["c"]
    conn.close()
    return n


def increment_views(code: str, user_id: int):
    conn = get_conn()
    conn.execute("UPDATE movies SET views = views + 1 WHERE code = ?", (code,))
    movie = conn.execute("SELECT id FROM movies WHERE code=?", (code,)).fetchone()
    if movie:
        conn.execute(
            "INSERT INTO view_logs (user_id, movie_id) VALUES (?,?)",
            (user_id, movie["id"])
        )
    conn.commit()
    conn.close()


def get_top_movies(limit=10):
    conn = get_conn()
    rows = conn.execute(
        "SELECT code, title, views FROM movies ORDER BY views DESC LIMIT ?",
        (limit,)
    ).fetchall()
    conn.close()
    return [dict(r) for r in rows]


def search_movies(query: str):
    conn = get_conn()
    rows = conn.execute(
        "SELECT code, title, description FROM movies WHERE title LIKE ? LIMIT 10",
        (f"%{query}%",)
    ).fetchall()
    conn.close()
    return [dict(r) for r in rows]


def get_recent_movies(limit=5):
    conn = get_conn()
    rows = conn.execute(
        "SELECT code, title, added_at FROM movies ORDER BY added_at DESC LIMIT ?",
        (limit,)
    ).fetchall()
    conn.close()
    return [dict(r) for r in rows]
