
import sqlite3
import json

from pathlib import Path
from sqlalchemy import text

from app.database import engine


BASE_DIR = Path(__file__).resolve().parent

SQLITE_PATH = BASE_DIR / "chat_history.db"


def migrate():

    if not SQLITE_PATH.exists():
        raise FileNotFoundError(
            f"SQLite database not found: {SQLITE_PATH}"
        )

    sqlite_connection = sqlite3.connect(SQLITE_PATH)
    sqlite_connection.row_factory = sqlite3.Row

    try:
        conversations = sqlite_connection.execute(
            "SELECT * FROM conversations"
        ).fetchall()

        messages = sqlite_connection.execute(
            "SELECT * FROM messages ORDER BY id ASC"
        ).fetchall()

        print(f"Found {len(conversations)} conversations.")
        print(f"Found {len(messages)} messages.")

        with engine.begin() as postgres_connection:

            # Avoid duplicate conversations.
            for conversation in conversations:

                postgres_connection.execute(
                    text("""
                        INSERT INTO conversations
                        (id, workspace_id, title, created_at, updated_at)
                        VALUES (
                            :id,
                            :workspace_id,
                            :title,
                            :created_at,
                            :updated_at
                        )
                        ON CONFLICT (id) DO NOTHING
                    """),
                    {
                        "id": conversation["id"],
                        "workspace_id": conversation["workspace_id"],
                        "title": conversation["title"],
                        "created_at": conversation["created_at"],
                        "updated_at": conversation["updated_at"],
                    }
                )

            # Avoid duplicate messages.
            for message in messages:

                sources = json.loads(
                    message["sources_json"] or "[]"
                )

                postgres_connection.execute(
                    text("""
                        INSERT INTO messages
                        (id, conversation_id, role, content,
                         sources_json, created_at)
                        VALUES (
                            :id,
                            :conversation_id,
                            :role,
                            :content,
                            :sources_json,
                            :created_at
                        )
                        ON CONFLICT (id) DO NOTHING
                    """),
                    {
                        "id": message["id"],
                        "conversation_id": message["conversation_id"],
                        "role": message["role"],
                        "content": message["content"],
                        "sources_json": json.dumps(
                            sources,
                            ensure_ascii=False
                        ),
                        "created_at": message["created_at"],
                    }
                )

            # Synchronize the auto-incrementing message ID.
            postgres_connection.execute(
                text("""
                    SELECT setval(
                        pg_get_serial_sequence('messages', 'id'),
                        COALESCE((SELECT MAX(id) FROM messages), 1),
                        EXISTS (SELECT 1 FROM messages)
                    )
                """)
            )

        print("\nMigration completed successfully!")

    finally:
        sqlite_connection.close()


if __name__ == "__main__":
    migrate()
