
from app.services.embedding import embedding_service
from app.services.vector_store import vector_store


class RetrievalService:

    def retrieve(
        self,
        question: str,
        workspace_id: int,
        top_k: int = 3
    ):
        # Validate question
        if not question or not question.strip():
            raise ValueError("Question cannot be empty.")

        # Validate workspace
        if workspace_id not in [1, 2, 3, 4]:
            raise ValueError("Invalid workspace ID.")

        # Validate result count
        if not isinstance(top_k, int) or isinstance(top_k, bool) or top_k < 1:
            raise ValueError("top_k must be a positive integer.")

        # Convert question into embedding
        query_embedding = embedding_service.generate_embedding(
            question.strip()
        )

        # Search relevant chunks in ChromaDB
        results = vector_store.search(
            workspace_id=workspace_id,
            query_embedding=query_embedding,
            n_results=top_k
        )

        # Prepare retrieval response
        retrieved_chunks = []

        for result in results:
            retrieved_chunks.append({
                "content": result["content"],
                "document_id": result["metadata"]["document_id"],
                "chunk_index": result["metadata"]["chunk_index"],
                "distance": result["distance"]
            })

        return {
            "question": question,
            "workspace_id": workspace_id,
            "total_results": len(retrieved_chunks),
            "results": retrieved_chunks
        }


# Create retrieval service
retrieval_service = RetrievalService()
