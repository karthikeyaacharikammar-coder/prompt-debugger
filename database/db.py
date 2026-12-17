"""
database/db.py
SQLite persistence layer for Prompt Debugger.

Tables
------
users        : account records (hashed passwords only)
prompts      : every prompt a user has analyzed / improved
activity     : lightweight event log used for the dashboard "Recent Activity" feed
app_settings : simple key/value store, used for admin-configured runtime
               settings such as the Gemini API key

All queries are parameterized (no string-formatted SQL) to avoid injection.
"""

from __future__ import annotations

import sqlite3
import os
from contextlib import contextmanager
from datetime import datetime
from typing import Any, Optional

DB_PATH = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "data", "prompt_debugger.db")


def _ensure_data_dir() -> None:
    os.makedirs(os.path.dirname(DB_PATH), exist_ok=True)


@contextmanager
def get_connection():
    """Yield a SQLite connection with row access by column name."""
    _ensure_data_dir()
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    conn.execute("PRAGMA foreign_keys = ON")
    try:
        yield conn
        conn.commit()
    finally:
        conn.close()


def init_db() -> None:
    """Create tables if they do not already exist. Never drops existing data."""
    with get_connection() as conn:
        conn.execute(
            """
            CREATE TABLE IF NOT EXISTS users (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                username TEXT UNIQUE NOT NULL,
                email TEXT UNIQUE NOT NULL,
                password_hash TEXT NOT NULL,
                salt TEXT NOT NULL,
                role TEXT NOT NULL DEFAULT 'user',
                created_at TEXT NOT NULL
            )
            """
        )
        conn.execute(
            """
            CREATE TABLE IF NOT EXISTS prompts (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                user_id INTEGER NOT NULL,
                original_prompt TEXT NOT NULL,
                improved_prompt TEXT,
                style TEXT,
                category TEXT,
                overall_score REAL,
                issues TEXT,
                suggestions TEXT,
                created_at TEXT NOT NULL,
                FOREIGN KEY (user_id) REFERENCES users(id) ON DELETE CASCADE
            )
            """
        )
        conn.execute(
            """
            CREATE TABLE IF NOT EXISTS activity (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                user_id INTEGER NOT NULL,
                action TEXT NOT NULL,
                details TEXT,
                created_at TEXT NOT NULL,
                FOREIGN KEY (user_id) REFERENCES users(id) ON DELETE CASCADE
            )
            """
        )
        conn.execute(
            """
            CREATE TABLE IF NOT EXISTS app_settings (
                key TEXT PRIMARY KEY,
                value TEXT,
                updated_at TEXT NOT NULL,
                updated_by INTEGER
            )
            """
        )
        # Bootstrap a default admin only if the users table is empty, so a fresh
        # install always has a way in. Uses a random password shown once.
        conn.commit()


# ----------------------------------------------------------------------
# Users
# ----------------------------------------------------------------------

def create_user(username: str, email: str, password_hash: str, salt: str, role: str = "user") -> int:
    with get_connection() as conn:
        cur = conn.execute(
            "INSERT INTO users (username, email, password_hash, salt, role, created_at) "
            "VALUES (?, ?, ?, ?, ?, ?)",
            (username, email, password_hash, salt, role, datetime.utcnow().isoformat()),
        )
        return cur.lastrowid


def get_user_by_username(username: str) -> Optional[sqlite3.Row]:
    with get_connection() as conn:
        cur = conn.execute("SELECT * FROM users WHERE username = ?", (username,))
        return cur.fetchone()


def get_user_by_email(email: str) -> Optional[sqlite3.Row]:
    with get_connection() as conn:
        cur = conn.execute("SELECT * FROM users WHERE email = ?", (email,))
        return cur.fetchone()


def get_user_by_id(user_id: int) -> Optional[sqlite3.Row]:
    with get_connection() as conn:
        cur = conn.execute("SELECT * FROM users WHERE id = ?", (user_id,))
        return cur.fetchone()


def username_or_email_exists(username: str, email: str) -> bool:
    with get_connection() as conn:
        cur = conn.execute(
            "SELECT 1 FROM users WHERE username = ? OR email = ? LIMIT 1", (username, email)
        )
        return cur.fetchone() is not None


def count_users() -> int:
    with get_connection() as conn:
        cur = conn.execute("SELECT COUNT(*) AS c FROM users")
        return cur.fetchone()["c"]


def list_users() -> list[sqlite3.Row]:
    with get_connection() as conn:
        cur = conn.execute("SELECT id, username, email, role, created_at FROM users ORDER BY created_at DESC")
        return cur.fetchall()


# ----------------------------------------------------------------------
# Prompts / history
# ----------------------------------------------------------------------

def save_prompt(
    user_id: int,
    original_prompt: str,
    improved_prompt: Optional[str],
    style: Optional[str],
    category: Optional[str],
    overall_score: Optional[float],
    issues: Optional[str],
    suggestions: Optional[str],
) -> int:
    with get_connection() as conn:
        cur = conn.execute(
            """
            INSERT INTO prompts
                (user_id, original_prompt, improved_prompt, style, category,
                 overall_score, issues, suggestions, created_at)
            VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)
            """,
            (
                user_id,
                original_prompt,
                improved_prompt,
                style,
                category,
                overall_score,
                issues,
                suggestions,
                datetime.utcnow().isoformat(),
            ),
        )
        return cur.lastrowid


def get_user_prompts(user_id: int, limit: int = 100) -> list[sqlite3.Row]:
    with get_connection() as conn:
        cur = conn.execute(
            "SELECT * FROM prompts WHERE user_id = ? ORDER BY created_at DESC LIMIT ?",
            (user_id, limit),
        )
        return cur.fetchall()


def get_prompt_by_id(prompt_id: int, user_id: int) -> Optional[sqlite3.Row]:
    with get_connection() as conn:
        cur = conn.execute(
            "SELECT * FROM prompts WHERE id = ? AND user_id = ?", (prompt_id, user_id)
        )
        return cur.fetchone()


def delete_prompt(prompt_id: int, user_id: int) -> None:
    with get_connection() as conn:
        conn.execute("DELETE FROM prompts WHERE id = ? AND user_id = ?", (prompt_id, user_id))


def user_stats(user_id: int) -> dict[str, Any]:
    with get_connection() as conn:
        total = conn.execute(
            "SELECT COUNT(*) AS c FROM prompts WHERE user_id = ?", (user_id,)
        ).fetchone()["c"]
        avg_score = conn.execute(
            "SELECT AVG(overall_score) AS a FROM prompts WHERE user_id = ? AND overall_score IS NOT NULL",
            (user_id,),
        ).fetchone()["a"]
        categories = conn.execute(
            "SELECT DISTINCT category FROM prompts WHERE user_id = ? AND category IS NOT NULL",
            (user_id,),
        ).fetchall()
        styles = conn.execute(
            "SELECT DISTINCT style FROM prompts WHERE user_id = ? AND style IS NOT NULL",
            (user_id,),
        ).fetchall()
        return {
            "total_prompts": total,
            "avg_score": round(avg_score, 1) if avg_score is not None else 0.0,
            "categories_used": len(categories),
            "styles_used": len(styles),
        }


# ----------------------------------------------------------------------
# Activity feed
# ----------------------------------------------------------------------

def log_activity(user_id: int, action: str, details: str = "") -> None:
    with get_connection() as conn:
        conn.execute(
            "INSERT INTO activity (user_id, action, details, created_at) VALUES (?, ?, ?, ?)",
            (user_id, action, details, datetime.utcnow().isoformat()),
        )


def recent_activity(user_id: int, limit: int = 10) -> list[sqlite3.Row]:
    with get_connection() as conn:
        cur = conn.execute(
            "SELECT * FROM activity WHERE user_id = ? ORDER BY created_at DESC LIMIT ?",
            (user_id, limit),
        )
        return cur.fetchall()


# ----------------------------------------------------------------------
# App settings (admin-configurable, e.g. GEMINI_API_KEY)
# ----------------------------------------------------------------------

def set_setting(key: str, value: str, updated_by: Optional[int] = None) -> None:
    """Insert or update a single app-wide setting."""
    with get_connection() as conn:
        conn.execute(
            """
            INSERT INTO app_settings (key, value, updated_at, updated_by)
            VALUES (?, ?, ?, ?)
            ON CONFLICT(key) DO UPDATE SET
                value = excluded.value,
                updated_at = excluded.updated_at,
                updated_by = excluded.updated_by
            """,
            (key, value, datetime.utcnow().isoformat(), updated_by),
        )


def get_setting(key: str) -> Optional[str]:
    with get_connection() as conn:
        cur = conn.execute("SELECT value FROM app_settings WHERE key = ?", (key,))
        row = cur.fetchone()
        return row["value"] if row else None


def get_setting_meta(key: str) -> Optional[sqlite3.Row]:
    """Return the full settings row (value, updated_at, updated_by) for display purposes."""
    with get_connection() as conn:
        cur = conn.execute("SELECT * FROM app_settings WHERE key = ?", (key,))
        return cur.fetchone()


def delete_setting(key: str) -> None:
    with get_connection() as conn:
        conn.execute("DELETE FROM app_settings WHERE key = ?", (key,))
