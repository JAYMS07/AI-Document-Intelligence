
from app.services.vector_store import vector_store

# Get HR workspace collection
collection = vector_store.get_or_create_collection(1)

# Delete only the sample test document
collection.delete(
    where={"document_id": "test_document_001"}
)

print("Sample test data removed.")

print("Remaining chunks in HR workspace:", collection.count())
