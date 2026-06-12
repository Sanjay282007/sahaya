"""
Episodic memory management for Sahaya.
- Tracks recurring themes and concerns across sessions.
- Infers user preferences and emotional patterns.
- Persistent via SQLite.
"""

import json
import sqlite3
from pathlib import Path
from typing import List, Optional, Dict
from datetime import datetime

DB_PATH = Path("sahaya_memory.db")


def _get_conn() -> sqlite3.Connection:
    conn = sqlite3.connect(str(DB_PATH))
    conn.execute(
        """
        CREATE TABLE IF NOT EXISTS episodes (
            session_id TEXT,
            turn       INTEGER,
            summary    TEXT,
            created_at TEXT
        )
        """
    )
    conn.execute(
        """
        CREATE TABLE IF NOT EXISTS user_profile (
            session_id         TEXT PRIMARY KEY,
            recurring_themes   TEXT,
            previous_concerns  TEXT,
            therapeutic_style  TEXT,
            emotional_pattern  TEXT,
            user_preferences   TEXT,
            updated_at         TEXT
        )
        """
    )
    conn.commit()
    return conn


def save_episode_summary(session_id: str, turn: int, summary: str) -> None:
    conn = _get_conn()
    conn.execute(
        "INSERT INTO episodes (session_id, turn, summary, created_at) VALUES (?,?,?,?)",
        (session_id, turn, summary, datetime.utcnow().isoformat()),
    )
    conn.commit()
    conn.close()


def get_recent_episodes(session_id: str, limit: int = 3) -> List[str]:
    conn = _get_conn()
    rows = conn.execute(
        "SELECT summary FROM episodes WHERE session_id=? ORDER BY turn DESC LIMIT ?",
        (session_id, limit),
    ).fetchall()
    conn.close()
    return [r[0] for r in reversed(rows)]


def update_user_profile(
    session_id: str,
    recurring_themes: List[str],
    previous_concerns: List[str],
    therapeutic_style: Optional[str] = None,
    emotional_pattern: Optional[str] = None,
    user_preferences: Optional[Dict] = None,
) -> None:
    conn = _get_conn()
    
    # Load existing to merge if needed, or just overwrite as per state
    conn.execute(
        """
        INSERT INTO user_profile
            (session_id, recurring_themes, previous_concerns, therapeutic_style, emotional_pattern, user_preferences, updated_at)
        VALUES (?,?,?,?,?,?,?)
        ON CONFLICT(session_id) DO UPDATE SET
            recurring_themes=excluded.recurring_themes,
            previous_concerns=excluded.previous_concerns,
            therapeutic_style=excluded.therapeutic_style,
            emotional_pattern=excluded.emotional_pattern,
            user_preferences=excluded.user_preferences,
            updated_at=excluded.updated_at
        """,
        (
            session_id,
            json.dumps(list(set(recurring_themes))),
            json.dumps(list(set(previous_concerns))),
            therapeutic_style or "supportive",
            emotional_pattern or "",
            json.dumps(user_preferences or {}),
            datetime.utcnow().isoformat(),
        ),
    )
    conn.commit()
    conn.close()


def load_user_profile(session_id: str) -> dict:
    conn = _get_conn()
    row = conn.execute(
        "SELECT recurring_themes, previous_concerns, therapeutic_style, emotional_pattern, user_preferences "
        "FROM user_profile WHERE session_id=?",
        (session_id,),
    ).fetchone()
    conn.close()
    if not row:
        return {
            "recurring_themes": [],
            "previous_concerns": [],
            "therapeutic_style": "supportive",
            "emotional_pattern": "",
            "user_preferences": {},
        }
    return {
        "recurring_themes": json.loads(row[0] or "[]"),
        "previous_concerns": json.loads(row[1] or "[]"),
        "therapeutic_style": row[2] or "supportive",
        "emotional_pattern": row[3] or "",
        "user_preferences": json.loads(row[4] or "{}"),
    }


def build_memory_context(session_id: str, limit: int = 3) -> str:
    profile = load_user_profile(session_id)
    episodes = get_recent_episodes(session_id, limit=limit)

    parts = []
    if profile["previous_concerns"]:
        concerns = ", ".join(profile["previous_concerns"][-5:])
        parts.append(f"Recent concerns discussed: {concerns}")
    if profile["recurring_themes"]:
        themes = ", ".join(profile["recurring_themes"][-5:])
        parts.append(f"Long-term themes: {themes}")
    if profile["emotional_pattern"]:
        parts.append(f"Emotional observation: {profile['emotional_pattern']}")
    if episodes:
        parts.append("Summary of past interactions: " + " | ".join(episodes))

    return "\n".join(parts) if parts else "This is a new conversation. Be welcoming."
