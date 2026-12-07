
from fastapi import APIRouter, HTTPException
from pydantic import BaseModel, Field

from app.services.question_answering import question_answering_service

router = APIRouter()


class ChatRequest(BaseModel):
    question: str = Field(min_length=1, max_length=2000)
    top_k: int = Field(default=3, ge=1, le=10)


@router.post("/api/workspaces/{workspace_id}/chat")
def chat_with_documents(workspace_id: int, request: ChatRequest):
    try:
        result = question_answering_service.answer_question(
            question=request.question,
            workspace_id=workspace_id,
            top_k=request.top_k
        )

        return {
            "success": True,
            "question": result["question"],
            "workspace_id": result["workspace_id"],
            "answer": result["answer"],
            "total_sources": result["total_sources"],
            "sources": result["sources"]
        }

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
