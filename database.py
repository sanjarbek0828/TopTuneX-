import sqlite3
import time
from typing import Any, Dict, List, Optional
from config import settings


class Database:
    def __init__(self):
        self.db_path = settings.DATABASE_PATH
        self._init_db()

    def _connect(self) -> sqlite3.Connection:
        conn = sqlite3.connect(self.db_path)
        conn.row_factory = sqlite3.Row
        return conn

    def _init_db(self) -> None:
        with self._connect() as conn:
            conn.execute("""
                CREATE TABLE IF NOT EXISTS users (
                    user_id INTEGER PRIMARY KEY,
                    username TEXT,
                    first_name TEXT,
                    last_name TEXT,
                    joined_at REAL,
                    last_active REAL,
                    download_count INTEGER DEFAULT 0
                )
            """)
            conn.commit()

    def upsert_user(
        self,
        user_id: int,
        username: Optional[str] = None,
        first_name: Optional[str] = None,
        last_name: Optional[str] = None,
    ) -> None:
        now = time.time()
        with self._connect() as conn:
            conn.execute(
                """
                INSERT INTO users (user_id, username, first_name, last_name, joined_at, last_active)
                VALUES (?, ?, ?, ?, ?, ?)
                ON CONFLICT(user_id) DO UPDATE SET
                    username = excluded.username,
                    first_name = excluded.first_name,
                    last_name = excluded.last_name,
                    last_active = excluded.last_active
                """,
                (user_id, username, first_name, last_name, now, now),
            )
            conn.commit()

    def increment_downloads(self, user_id: int) -> None:
        with self._connect() as conn:
            conn.execute(
                "UPDATE users SET download_count = download_count + 1, last_active = ? WHERE user_id = ?",
                (time.time(), user_id),
            )
            conn.commit()

    def get_stats(self) -> Dict[str, Any]:
        with self._connect() as conn:
            total = conn.execute("SELECT COUNT(*) FROM users").fetchone()[0]
            downloads = conn.execute("SELECT COALESCE(SUM(download_count), 0) FROM users").fetchone()[0]
            active_today = conn.execute(
                "SELECT COUNT(*) FROM users WHERE last_active > ?",
                (time.time() - 86400,),
            ).fetchone()[0]
            active_week = conn.execute(
                "SELECT COUNT(*) FROM users WHERE last_active > ?",
                (time.time() - 604800,),
            ).fetchone()[0]
        return {
            "total_users": total,
            "total_downloads": downloads,
            "active_today": active_today,
            "active_week": active_week,
        }

    def get_users(self, limit: int = 20, offset: int = 0) -> List[Dict[str, Any]]:
        with self._connect() as conn:
            rows = conn.execute(
                """
                SELECT user_id, username, first_name, last_name, joined_at, last_active, download_count
                FROM users ORDER BY last_active DESC LIMIT ? OFFSET ?
                """,
                (limit, offset),
            ).fetchall()
        return [dict(row) for row in rows]

    def get_user_count(self) -> int:
        with self._connect() as conn:
            return conn.execute("SELECT COUNT(*) FROM users").fetchone()[0]


db = Database()
