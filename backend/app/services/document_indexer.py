
import json
from pathlib import Path

from app.services.embedding import embedding_service
from app.services.vector_store import vector_store


BASE_DIR = Path(__file__).resolve().parents[2]
CHUNK_DIR = BASE_DIR / "chunks"


class DocumentIndexer:

    def index_document(
        self,
        workspace_id: int,
        document_id: str,
        chunk_filename: str
    ):
        chunk_file = (
            CHUNK_DIR
            / str(workspace_id)
            / chunk_filename
        )

        if not chunk_file.exists():
            raise FileNotFoundError(
                f"Chunk file not found: {chunk_file}"
            )

        with open(chunk_file, "r", encoding="utf-8") as file:
            chunks = json.load(file)

        if not chunks:
            return 0

        # Validate chunk structure and document IDs
        for chunk in chunks:
            if "chunk_index" not in chunk or "content" not in chunk:
                raise ValueError("Invalid chunk structure.")

            if chunk.get("document_id") != document_id:
                raise ValueError(
                    "Document ID in chunk does not match the requested document."
                )

        # Generate embeddings
        texts = [chunk["content"] for chunk in chunks]

        embeddings = embedding_service.generate_embeddings(texts)

        # Store chunks and embeddings in ChromaDB
        stored_count = vector_store.add_document_chunks(
            workspace_id=workspace_id,
            document_id=document_id,
            chunks=chunks,
            embeddings=embeddings
        )

        print(
            f"Successfully indexed {stored_count} chunks "
            f"for document {document_id}"
        )

        return stored_count


document_indexer = DocumentIndexer()
