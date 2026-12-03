
from app.services.retrieval import retrieval_service


# Test question
question = "What programming and database technologies does the applicant know?"

# Search in HR workspace
workspace_id = 1

print("\n========== KNOWBASE RETRIEVAL TEST ==========")

results = retrieval_service.retrieve(
    question=question,
    workspace_id=workspace_id,
    top_k=3
)

print("\nQuestion:")
print(results["question"])

print("\nWorkspace ID:")
print(results["workspace_id"])

print("\nTotal retrieved chunks:")
print(results["total_results"])

print("\n========== RETRIEVED DOCUMENT CONTENT ==========")

for index, result in enumerate(results["results"], start=1):

    print(f"\nResult {index}")

    print("Document ID:", result["document_id"])

    print("Chunk Index:", result["chunk_index"])

    print("Distance:", round(result["distance"], 4))

    print("\nContent:")
    print(result["content"])

print("\nRetrieval test completed successfully!")
