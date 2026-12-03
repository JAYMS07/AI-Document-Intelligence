
from app.services.vector_store import vector_store
from app.services.embedding import embedding_service


# Sample document chunks
chunks = [
    {
        "chunk_index": 0,
        "content": "Employees receive 20 annual leave days."
    },
    {
        "chunk_index": 1,
        "content": "Employees can apply for medical leave."
    },
    {
        "chunk_index": 2,
        "content": "The company uses Python for backend development."
    }
]

# Generate embeddings
texts = [chunk["content"] for chunk in chunks]

embeddings = embedding_service.generate_embeddings(texts)

# Store chunks in HR workspace
stored_count = vector_store.add_document_chunks(
    workspace_id=1,
    document_id="test_document_001",
    chunks=chunks,
    embeddings=embeddings
)

print("\nStored chunks:", stored_count)

# Search
question = "How many annual leave days do employees get?"

query_embedding = embedding_service.generate_embedding(question)

results = vector_store.search(
    workspace_id=1,
    query_embedding=query_embedding,
    n_results=2
)

print("\n========== VECTOR SEARCH RESULTS ==========")

for result in results:
    print("\nContent:", result["content"])
    print("Metadata:", result["metadata"])
    print("Distance:", result["distance"])

print("\nVector database test completed!")
