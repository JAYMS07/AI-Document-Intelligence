
from app.services.document_indexer import document_indexer
from app.services.vector_store import vector_store
from app.services.embedding import embedding_service


workspace_id = 1

document_id = "6446f5d9ed534894a973a4c8247fc8c8"

chunk_filename = "6446f5d9ed534894a973a4c8247fc8c8.json"


print("\n========== KNOWBASE DOCUMENT INDEXING TEST ==========")

# Index actual document
stored_count = document_indexer.index_document(
    workspace_id=workspace_id,
    document_id=document_id,
    chunk_filename=chunk_filename
)

print("\nTotal indexed chunks:", stored_count)

# Search indexed document
question = "What programming and database technologies does the applicant know?"

query_embedding = embedding_service.generate_embedding(question)

results = vector_store.search(
    workspace_id=workspace_id,
    query_embedding=query_embedding,
    n_results=3
)

print("\n========== SEARCH RESULTS ==========")

for result in results:
    print("\nContent:")
    print(result["content"])

    print("\nMetadata:")
    print(result["metadata"])

    print("\nDistance:")
    print(result["distance"])

print("\nDocument indexing test completed!")
