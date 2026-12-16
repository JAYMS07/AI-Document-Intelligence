
from fastapi import APIRouter, HTTPException, Depends
from pydantic import BaseModel, Field

from app.models import User
from app.routes.auth import get_current_user

from app.services.dataset_question_answering import (
    dataset_question_answering_service
)
from app.services import conversation_store


router = APIRouter()


class DatasetQuestionRequest(BaseModel):
    question: str = Field(min_length=1, max_length=2000)
    sheet_name: str | None = None
    conversation_id: str | None = None


@router.post(
    "/api/workspaces/{workspace_id}/datasets/{dataset_id}/ask"
)
def ask_dataset_question(
    workspace_id: int,
    dataset_id: str,
    request: DatasetQuestionRequest,
    current_user: User = Depends(get_current_user)
):
    if workspace_id not in [1, 2, 3, 4]:
        raise HTTPException(404, "Workspace not found.")

    try:
        # 1. Validate existing conversation ownership.
        if request.conversation_id:
            conversation = conversation_store.get_conversation(
                request.conversation_id,
                workspace_id,
                current_user.id
            )

            if not conversation:
                raise HTTPException(
                    status_code=404,
                    detail="Conversation not found."
                )

            if conversation.get("conversation_type") != "dataset":
                raise HTTPException(
                    status_code=400,
                    detail="This is not a dataset conversation."
                )

            if str(conversation.get("dataset_id")) != str(dataset_id):
                raise HTTPException(
                    status_code=400,
                    detail="Conversation belongs to another dataset."
                )

        # 2. Analyze the dataset question.
        result = dataset_question_answering_service.answer_question(
            question=request.question,
            workspace_id=workspace_id,
            dataset_id=dataset_id,
            sheet_name=request.sheet_name
        )

        # 3. Create a conversation for the first question.
        conversation_id = request.conversation_id

        if not conversation_id:
            title = request.question.strip()[:80]

            conversation_id = conversation_store.create_conversation(
                workspace_id=workspace_id,
                user_id=current_user.id,
                title=title,
                conversation_type="dataset",
                dataset_id=dataset_id
            )

        # 4. Save user's question.
        conversation_store.save_message(
            conversation_id=conversation_id,
            user_id=current_user.id,
            role="user",
            content=request.question
        )

        # 5. Save AI answer and calculated result.
        conversation_store.save_message(
            conversation_id=conversation_id,
            user_id=current_user.id,
            role="assistant",
            content=result["answer"],
            sources=[],
            analysis_result=result["calculated_result"]
        )

        # 6. Return result.
        result["conversation_id"] = conversation_id

        return result

    except HTTPException:
        raise

    except ValueError as error:
        raise HTTPException(
            status_code=400,
            detail=str(error)
        ) from error

    except FileNotFoundError as error:
        raise HTTPException(
            status_code=404,
            detail=str(error)
        ) from error

    except Exception as error:
        print("Dataset question error:", str(error))

        raise HTTPException(
            status_code=500,
            detail="Unable to analyze the selected dataset."
        ) from error
