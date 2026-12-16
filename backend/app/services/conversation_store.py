
import json
import uuid

from datetime import datetime, timezone

from sqlalchemy import select, func

from app.database import SessionLocal
from app.models import Conversation, Message


# ==========================================
# CREATE CONVERSATION
# ==========================================

def create_conversation(
    workspace_id,
    user_id,
    title="New conversation",
    conversation_type="document",
    dataset_id=None
):
    if conversation_type not in ("document", "dataset"):
        raise ValueError("Invalid conversation type.")

    if conversation_type == "document":
        dataset_id = None

    if conversation_type == "dataset" and not dataset_id:
        raise ValueError("Dataset ID is required.")

    conversation_id = uuid.uuid4().hex
    now = datetime.now(timezone.utc)

    with SessionLocal() as db:
        conversation = Conversation(
            id=conversation_id,
            workspace_id=workspace_id,
            user_id=user_id,
            title=title,
            conversation_type=conversation_type,
            dataset_id=str(dataset_id) if dataset_id is not None else None,
            created_at=now,
            updated_at=now
        )

        db.add(conversation)
        db.commit()

    return conversation_id


# ==========================================
# SAVE MESSAGE
# ==========================================

def save_message(
    conversation_id,
    user_id,
    role,
    content,
    sources=None,
    analysis_result=None
):
    now = datetime.now(timezone.utc)

    sources_json = json.dumps(
        sources if sources is not None else [],
        ensure_ascii=False
    )

    analysis_result_json = (
        json.dumps(analysis_result, ensure_ascii=False, default=str)
        if analysis_result is not None
        else None
    )

    with SessionLocal() as db:
        statement = select(Conversation).where(
            Conversation.id == conversation_id,
            Conversation.user_id == user_id
        )

        conversation = db.execute(statement).scalar_one_or_none()

        if conversation is None:
            raise ValueError("Conversation not found.")

        message = Message(
            conversation_id=conversation_id,
            role=role,
            content=content,
            sources_json=sources_json,
            analysis_result_json=analysis_result_json,
            created_at=now
        )

        conversation.updated_at = now

        db.add(message)
        db.commit()


# ==========================================
# LIST CONVERSATIONS
# ==========================================

def list_conversations(workspace_id, user_id):
    with SessionLocal() as db:
        statement = (
            select(
                Conversation.id,
                Conversation.workspace_id,
                Conversation.title,
                Conversation.conversation_type,
                Conversation.dataset_id,
                Conversation.created_at,
                Conversation.updated_at,
                func.count(Message.id).label("message_count")
            )
            .outerjoin(
                Message,
                Conversation.id == Message.conversation_id
            )
            .where(
                Conversation.workspace_id == workspace_id,
                Conversation.user_id == user_id
            )
            .group_by(Conversation.id)
            .order_by(Conversation.updated_at.desc())
        )

        rows = db.execute(statement).all()

        return [
            {
                "id": row.id,
                "workspace_id": row.workspace_id,
                "title": row.title,
                "conversation_type": row.conversation_type,
                "dataset_id": row.dataset_id,
                "created_at": row.created_at,
                "updated_at": row.updated_at,
                "message_count": row.message_count
            }
            for row in rows
        ]


# ==========================================
# GET SINGLE CONVERSATION
# ==========================================

def get_conversation(conversation_id, workspace_id, user_id):
    with SessionLocal() as db:
        statement = select(Conversation).where(
            Conversation.id == conversation_id,
            Conversation.workspace_id == workspace_id,
            Conversation.user_id == user_id
        )

        conversation = db.execute(statement).scalar_one_or_none()

        if conversation is None:
            return None

        result = {
            "id": conversation.id,
            "workspace_id": conversation.workspace_id,
            "user_id": conversation.user_id,
            "title": conversation.title,
            "conversation_type": conversation.conversation_type,
            "dataset_id": conversation.dataset_id,
            "created_at": conversation.created_at,
            "updated_at": conversation.updated_at,
            "messages": []
        }

        for message in conversation.messages:
            result["messages"].append({
                "id": message.id,
                "conversation_id": message.conversation_id,
                "role": message.role,
                "content": message.content,
                "sources": json.loads(message.sources_json or "[]"),
                "analysis_result": (
                    json.loads(message.analysis_result_json)
                    if message.analysis_result_json
                    else None
                ),
                "created_at": message.created_at
            })

        return result


# ==========================================
# RENAME CONVERSATION
# ==========================================

def rename_conversation(conversation_id, workspace_id, user_id, title):
    now = datetime.now(timezone.utc)

    with SessionLocal() as db:
        statement = select(Conversation).where(
            Conversation.id == conversation_id,
            Conversation.workspace_id == workspace_id,
            Conversation.user_id == user_id
        )

        conversation = db.execute(statement).scalar_one_or_none()

        if conversation is None:
            return False

        conversation.title = title
        conversation.updated_at = now

        db.commit()

        return True


# ==========================================
# DELETE CONVERSATION
# ==========================================

def delete_conversation(conversation_id, workspace_id, user_id):
    with SessionLocal() as db:
        statement = select(Conversation).where(
            Conversation.id == conversation_id,
            Conversation.workspace_id == workspace_id,
            Conversation.user_id == user_id
        )

        conversation = db.execute(statement).scalar_one_or_none()

        if conversation is None:
            return False

        db.delete(conversation)
        db.commit()

        return True
