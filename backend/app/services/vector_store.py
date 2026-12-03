
import chromadb
from pathlib import Path


# Persistent database directory
BASE_DIR = Path(__file__).resolve().parents[2]
CHROMA_DIR = BASE_DIR / "chroma_db"


class VectorStore:

    def __init__(self):
        self.client = chromadb.PersistentClient(
            path=str(CHROMA_DIR)
        )

    def get_or_create_collection(self, workspace_id: int):
        collection_name = f"workspace_{workspace_id}"

        collection = self.client.get_or_create_collection(
            name=collection_name,
            metadata={"description": f"KnowBase workspace {workspace_id}"}
        )

        return collection

    def add_document_chunks(
        self,
        workspace_id: int,
        document_id: str,
        chunks: list[dict],
        embeddings: list[list[float]]
    ):
        if len(chunks) != len(embeddings):
            raise ValueError("Chunks and embeddings count must match.")

        if not chunks:
            return

        collection = self.get_or_create_collection(workspace_id)

        ids = [
            f"{document_id}_chunk_{chunk['chunk_index']}"
            for chunk in chunks
        ]

        documents = [
            chunk["content"]
            for chunk in chunks
        ]

        metadatas = [
            {
                "document_id": document_id,
                "chunk_index": chunk["chunk_index"]
            }
            for chunk in chunks
        ]

        collection.upsert(
            ids=ids,
            documents=documents,
            embeddings=embeddings,
            metadatas=metadatas
        )

        return len(ids)

    def search(
        self,
        workspace_id: int,
        query_embedding: list[float],
        n_results: int = 3
    ):
        collection = self.get_or_create_collection(workspace_id)

        if collection.count() == 0:
            return []

        results = collection.query(
            query_embeddings=[query_embedding],
            n_results=min(n_results, collection.count())
        )

        matches = []

        for index in range(len(results["ids"][0])):
            matches.append({
                "id": results["ids"][0][index],
                "content": results["documents"][0][index],
                "metadata": results["metadatas"][0][index],
                "distance": results["distances"][0][index]
            })

        return matches


# Create vector store service
vector_store = VectorStore()
