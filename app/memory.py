"""Small persistent SQLite conversation store for Phase 1."""
import os
import sqlite3
from pathlib import Path

DB_PATH = Path(os.getenv("NOVA_DB_PATH", "data/nova.sqlite3"))

def _connect():
    DB_PATH.parent.mkdir(parents=True, exist_ok=True)
    conn = sqlite3.connect(DB_PATH, timeout=10)
    conn.execute("""CREATE TABLE IF NOT EXISTS messages (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        conversation_id TEXT NOT NULL,
        role TEXT NOT NULL CHECK(role IN ('user','assistant')),
        content TEXT NOT NULL,
        created_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP
    )""")
    conn.execute("CREATE INDEX IF NOT EXISTS idx_messages_conversation ON messages(conversation_id, id)")
    return conn

def save_message(conversation_id: str, role: str, content: str) -> None:
    with _connect() as conn:
        conn.execute("INSERT INTO messages(conversation_id, role, content) VALUES (?, ?, ?)",
                     (conversation_id, role, content))

def load_messages(conversation_id: str, limit: int = 16) -> list[dict]:
    with _connect() as conn:
        rows = conn.execute(
            "SELECT role, content FROM messages WHERE conversation_id=? ORDER BY id DESC LIMIT ?",
            (conversation_id, max(1, min(limit, 40)))
        ).fetchall()
    return [{"role": role, "content": content} for role, content in reversed(rows)]

def clear_conversation(conversation_id: str) -> int:
    with _connect() as conn:
        cursor = conn.execute("DELETE FROM messages WHERE conversation_id=?", (conversation_id,))
        return cursor.rowcount
