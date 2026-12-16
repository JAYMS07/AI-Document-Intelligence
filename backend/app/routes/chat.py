
from typing import Optional

from fastapi import APIRouter, HTTPException, Depends
from pydantic import BaseModel, Field

from app.models import User
from app.routes.auth import get_current_user

from app.services.question_answering import question_answering_service
from app.services.conversation_store import (
    create_conversation,
    save_message,
    list_conversations,
    get_conversation,
    rename_conversation,
    delete_conversation
)

router = APIRouter()


# ==========================================
# REQUEST MODELS
# ==========================================

class ChatRequest(BaseModel):
    question: str = Field(min_length=1, max_length=2000)
    top_k: int = Field(default=3, ge=1, le=10)
    conversation_id: Optional[str] = None


class ConversationCreateRequest(BaseModel):
    title: str = Field(
        default="New conversation",
        min_length=1,
        max_length=100
    )


class ConversationRenameRequest(BaseModel):
    title: str = Field(min_length=1, max_length=100)


# ==========================================
# WORKSPACE VALIDATION
# ==========================================

def validate_workspace(workspace_id: int):
    if workspace_id not in [1, 2, 3, 4]:
        raise HTTPException(
            status_code=404,
            detail="Workspace not found."
        )


# ==========================================
# CREATE NEW CONVERSATION
# ==========================================

@router.post("/api/workspaces/{workspace_id}/conversations")
def create_new_conversation(
    workspace_id: int,
    request: ConversationCreateRequest,
    current_user: User = Depends(get_current_user)
):
    validate_workspace(workspace_id)

    title = request.title.strip()

    if not title:
        raise HTTPException(
            status_code=400,
            detail="Conversation title cannot be empty."
        )

    conversation_id = create_conversation(
        workspace_id,
        current_user.id,
        title
    )

    return {
        "success": True,
        "conversation_id": conversation_id,
        "title": title,
        "workspace_id": workspace_id
    }


# ==========================================
# GET CHAT HISTORY
# ==========================================

@router.get("/api/workspaces/{workspace_id}/conversations")
def get_chat_history(
    workspace_id: int,
    current_user: User = Depends(get_current_user)
):
    validate_workspace(workspace_id)

    conversations = list_conversations(
        workspace_id,
        current_user.id
    )

    return {
        "success": True,
        "workspace_id": workspace_id,
        "total": len(conversations),
        "conversations": conversations
    }


# ==========================================
# OPEN PREVIOUS CONVERSATION
# ==========================================

@router.get(
    "/api/workspaces/{workspace_id}/conversations/{conversation_id}"
)
def open_conversation(
    workspace_id: int,
    conversation_id: str,
    current_user: User = Depends(get_current_user)
):
    validate_workspace(workspace_id)

    conversation = get_conversation(
        conversation_id,
        workspace_id,
        current_user.id
    )

    if conversation is None:
        raise HTTPException(
            status_code=404,
            detail="Conversation not found."
        )

    return {
        "success": True,
        "conversation": conversation
    }


# ==========================================
# RENAME CONVERSATION
# ==========================================

@router.patch(
    "/api/workspaces/{workspace_id}/conversations/{conversation_id}"
)
def update_conversation_title(
    workspace_id: int,
    conversation_id: str,
    request: ConversationRenameRequest,
    current_user: User = Depends(get_current_user)
):
    validate_workspace(workspace_id)

    title = request.title.strip()

    if not title:
        raise HTTPException(
            status_code=400,
            detail="Conversation title cannot be empty."
        )

    updated = rename_conversation(
        conversation_id,
        workspace_id,
        current_user.id,
        title
    )

    if not updated:
        raise HTTPException(
            status_code=404,
            detail="Conversation not found."
        )

    return {
        "success": True,
        "message": "Conversation renamed successfully.",
        "title": title
    }


# ==========================================
# DELETE CONVERSATION
# ==========================================

@router.delete(
    "/api/workspaces/{workspace_id}/conversations/{conversation_id}"
)
def remove_conversation(
    workspace_id: int,
    conversation_id: str,
    current_user: User = Depends(get_current_user)
):
    validate_workspace(workspace_id)

    deleted = delete_conversation(
        conversation_id,
        workspace_id,
        current_user.id
    )

    if not deleted:
        raise HTTPException(
            status_code=404,
            detail="Conversation not found."
        )

    return {
        "success": True,
        "message": "Conversation deleted successfully."
    }


# ==========================================
# CHAT WITH DOCUMENTS AND SAVE HISTORY
# ==========================================

@router.post("/api/workspaces/{workspace_id}/chat")
def chat_with_documents(
    workspace_id: int,
    request: ChatRequest,
    current_user: User = Depends(get_current_user)
):
    validate_workspace(workspace_id)

    try:
        conversation_id = request.conversation_id

        # Verify conversation ownership.
        if conversation_id:
            existing = get_conversation(
                conversation_id,
                workspace_id,
                current_user.id
            )

            if existing is None:
                raise HTTPException(
                    status_code=404,
                    detail="Conversation not found."
                )

        # Generate answer using existing RAG + Gemini service.
        result = question_answering_service.answer_question(
            question=request.question,
            workspace_id=workspace_id,
            top_k=request.top_k
        )

        sources = result.get("sources", [])

        # Create a conversation for the first question.
        if not conversation_id:
            title = request.question.strip()[:60]

            conversation_id = create_conversation(
                workspace_id,
                current_user.id,
                title
            )

        # Save user question.
        save_message(
            conversation_id,
            current_user.id,
            "user",
            request.question
        )

        # Save AI answer and sources.
        save_message(
            conversation_id,
            current_user.id,
            "assistant",
            result["answer"],
            sources
        )

        return {
            "success": True,
            "conversation_id": conversation_id,
            "question": result["question"],
            "workspace_id": result["workspace_id"],
            "answer": result["answer"],
            "total_sources": result["total_sources"],
            "sources": sources
        }

    except HTTPException:
        raise

    except ValueError as error:
        raise HTTPException(
            status_code=400,
            detail=str(error)
        )

    except Exception as error:
        print("Chat API error:", str(error))

        raise HTTPException(
            status_code=500,
            detail="Unable to generate an answer. Please try again."
        )
