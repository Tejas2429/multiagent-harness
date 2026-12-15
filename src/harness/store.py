"""Small SQLite persistence layer for chats, memories, and approved actions."""

from __future__ import annotations

import json
import os
import sqlite3
from datetime import datetime, timezone
from pathlib import Path
from typing import Any


def _now() -> str:
    return datetime.now(timezone.utc).isoformat(timespec="seconds")


class Store:
    def __init__(self, path: str | None = None) -> None:
        self.path = path or os.getenv("HARNESS_DB", "data/harness.db")
        Path(self.path).parent.mkdir(parents=True, exist_ok=True)
        with self._connect() as db:
            db.executescript(
                """
                CREATE TABLE IF NOT EXISTS messages (
                    id INTEGER PRIMARY KEY, user_id TEXT NOT NULL,
                    thread_id TEXT NOT NULL, role TEXT NOT NULL,
                    content TEXT NOT NULL, created_at TEXT NOT NULL
                );
                CREATE INDEX IF NOT EXISTS idx_messages_thread
                    ON messages(user_id, thread_id, id);
                CREATE TABLE IF NOT EXISTS memories (
                    user_id TEXT NOT NULL, fact TEXT NOT NULL,
                    created_at TEXT NOT NULL, PRIMARY KEY(user_id, fact)
                );
                CREATE TABLE IF NOT EXISTS outbox (
                    id INTEGER PRIMARY KEY, user_id TEXT NOT NULL,
                    recipient TEXT NOT NULL, subject TEXT NOT NULL,
                    body TEXT NOT NULL, created_at TEXT NOT NULL
                );
                """
            )

    def _connect(self) -> sqlite3.Connection:
        db = sqlite3.connect(self.path)
        db.row_factory = sqlite3.Row
        return db

    def threads(self, user_id: str) -> list[dict[str, Any]]:
        with self._connect() as db:
            rows = db.execute(
                "SELECT thread_id, MIN(id) first_id, MIN(created_at) created_at "
                "FROM messages WHERE user_id=? GROUP BY thread_id "
                "ORDER BY first_id DESC", (user_id,)
            ).fetchall()
            result = []
            for row in rows:
                first = db.execute(
                    "SELECT content FROM messages WHERE user_id=? AND thread_id=? "
                    "ORDER BY id LIMIT 1", (user_id, row["thread_id"])
                ).fetchone()
                result.append({"id": row["thread_id"],
                               "title": (first["content"][:42] if first else "Chat")})
            return result

    def messages(self, user_id: str, thread_id: str) -> list[dict[str, str]]:
        with self._connect() as db:
            rows = db.execute(
                "SELECT role, content FROM messages WHERE user_id=? AND thread_id=? "
                "ORDER BY id", (user_id, thread_id)
            ).fetchall()
        return [dict(row) for row in rows]

    def add_message(self, user_id: str, thread_id: str, role: str, content: str) -> None:
        with self._connect() as db:
            db.execute("INSERT INTO messages(user_id,thread_id,role,content,created_at) "
                       "VALUES(?,?,?,?,?)", (user_id, thread_id, role, content, _now()))

    def memories(self, user_id: str) -> list[str]:
        with self._connect() as db:
            return [r["fact"] for r in db.execute(
                "SELECT fact FROM memories WHERE user_id=? ORDER BY created_at DESC",
                (user_id,)
            )]

    def remember(self, user_id: str, fact: str) -> None:
        with self._connect() as db:
            db.execute("INSERT OR IGNORE INTO memories VALUES(?,?,?)",
                       (user_id, fact.strip(), _now()))

    def forget(self, user_id: str, fact: str) -> None:
        with self._connect() as db:
            db.execute("DELETE FROM memories WHERE user_id=? AND fact=?", (user_id, fact))

    def approve_email(self, user_id: str, recipient: str, subject: str, body: str) -> None:
        with self._connect() as db:
            db.execute("INSERT INTO outbox(user_id,recipient,subject,body,created_at) "
                       "VALUES(?,?,?,?,?)", (user_id, recipient, subject, body, _now()))

    def outbox(self, user_id: str) -> list[dict[str, str]]:
        with self._connect() as db:
            rows = db.execute(
                "SELECT recipient,subject,body,created_at FROM outbox "
                "WHERE user_id=? ORDER BY id DESC", (user_id,)
            ).fetchall()
        return [dict(row) for row in rows]
