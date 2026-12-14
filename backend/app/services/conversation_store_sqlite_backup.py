
import sqlite3
import json
import uuid

from pathlib import Path
from datetime import datetime, timezone


# Database location: backend/chat_history.db
BASE_DIR = Path(__file__).resolve().parents[2]
DATABASE_PATH = BASE_DIR / "chat_history.db"


def get_connection():
    connection = sqlite3.connect(DATABASE_PATH)
    connection.row_factory = sqlite3.Row
    connection.execute("PRAGMA foreign_keys = ON")
    return connection


def initialize_database():
    with get_connection() as connection:

        connection.execute("""
            CREATE TABLE IF NOT EXISTS conversations (
                id TEXT PRIMARY KEY,
                workspace_id INTEGER NOT NULL,
                title TEXT NOT NULL,
                created_at TEXT NOT NULL,
                updated_at TEXT NOT NULL
            )
        """)

        connection.execute("""
            CREATE TABLE IF NOT EXISTS messages (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                conversation_id TEXT NOT NULL,
                role TEXT NOT NULL,
                content TEXT NOT NULL,
                sources_json TEXT NOT NULL DEFAULT '[]',
                created_at TEXT NOT NULL,
                FOREIGN KEY (conversation_id)
                    REFERENCES conversations(id)
                    ON DELETE CASCADE
            )
        """)


def create_conversation(workspace_id, title="New conversation"):
    conversation_id = uuid.uuid4().hex
    now = datetime.now(timezone.utc).isoformat()

    with get_connection() as connection:
        connection.execute("""
            INSERT INTO conversations
            (id, workspace_id, title, created_at, updated_at)
            VALUES (?, ?, ?, ?, ?)
        """, (conversation_id, workspace_id, title, now, now))

    return conversation_id


def save_message(conversation_id, role, content, sources=None):
    now = datetime.now(timezone.utc).isoformat()

    sources_json = json.dumps(
        sources if sources is not None else [],
        ensure_ascii=False
    )

    with get_connection() as connection:
        connection.execute("""
            INSERT INTO messages
            (conversation_id, role, content, sources_json, created_at)
            VALUES (?, ?, ?, ?, ?)
        """, (conversation_id, role, content, sources_json, now))

        connection.execute("""
            UPDATE conversations
            SET updated_at = ?
            WHERE id = ?
        """, (now, conversation_id))


def list_conversations(workspace_id):
    with get_connection() as connection:
        rows = connection.execute("""
            SELECT
                c.id,
                c.workspace_id,
                c.title,
                c.created_at,
                c.updated_at,
                COUNT(m.id) AS message_count
            FROM conversations c
            LEFT JOIN messages m
                ON c.id = m.conversation_id
            WHERE c.workspace_id = ?
            GROUP BY c.id
            ORDER BY c.updated_at DESC
        """, (workspace_id,)).fetchall()

    return [dict(row) for row in rows]


def get_conversation(conversation_id, workspace_id):
    with get_connection() as connection:
        conversation = connection.execute("""
            SELECT *
            FROM conversations
            WHERE id = ? AND workspace_id = ?
        """, (conversation_id, workspace_id)).fetchone()

        if conversation is None:
            return None

        messages = connection.execute("""
            SELECT *
            FROM messages
            WHERE conversation_id = ?
            ORDER BY id ASC
        """, (conversation_id,)).fetchall()

    result = dict(conversation)
    result["messages"] = []

    for message in messages:
        item = dict(message)
        item["sources"] = json.loads(item.pop("sources_json"))
        result["messages"].append(item)

    return result


def rename_conversation(conversation_id, workspace_id, title):
    now = datetime.now(timezone.utc).isoformat()

    with get_connection() as connection:
        cursor = connection.execute("""
            UPDATE conversations
            SET title = ?, updated_at = ?
            WHERE id = ? AND workspace_id = ?
        """, (title, now, conversation_id, workspace_id))

    return cursor.rowcount > 0


def delete_conversation(conversation_id, workspace_id):
    with get_connection() as connection:
        cursor = connection.execute("""
            DELETE FROM conversations
            WHERE id = ? AND workspace_id = ?
        """, (conversation_id, workspace_id))

    return cursor.rowcount > 0


# Create database tables when this module is imported.
initialize_database()
