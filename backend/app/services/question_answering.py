
from app.services.rag import rag_service
from app.services.llm import gemini_service


class QuestionAnsweringService:

    def answer_question(
        self,
        question: str,
        workspace_id: int,
        top_k: int = 3
    ):

        if not question or not question.strip():
            raise ValueError("Question cannot be empty.")

        # Step 1: Retrieve relevant documents
        rag_result = rag_service.process_question(
            question=question.strip(),
            workspace_id=workspace_id,
            top_k=top_k
        )

        # Step 2: Handle missing document context
        if not rag_result["prompt"]:
            return {
                "question": question,
                "workspace_id": workspace_id,
                "answer": (
                    "I could not find sufficient information "
                    "in the uploaded documents."
                ),
                "total_sources": 0,
                "sources": []
            }

        # Step 3: Generate answer using Gemini
        answer = gemini_service.generate_response(
            question=question.strip(),
            context=rag_result["context"],
            system_prompt=rag_result["prompt"]["system_prompt"]
        )

        # Step 4: Return answer and source references
        return {
            "question": question,
            "workspace_id": workspace_id,
            "answer": answer,
            "total_sources": rag_result["total_sources"],
            "sources": rag_result["sources"]
        }


question_answering_service = QuestionAnsweringService()
