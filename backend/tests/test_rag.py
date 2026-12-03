
from app.services.rag import rag_service


question = "What programming and database technologies does the applicant know?"

workspace_id = 1

print("\n========== KNOWBASE RAG TEST ==========")

result = rag_service.process_question(
    question=question,
    workspace_id=workspace_id,
    top_k=3
)

print("\nQuestion:")
print(result["question"])

print("\nWorkspace ID:")
print(result["workspace_id"])

print("\nTotal Sources Retrieved:")
print(result["total_sources"])

print("\n========== RETRIEVED CONTEXT ==========")
print(result["context"])

print("\n========== SYSTEM PROMPT ==========")

if result["prompt"]:
    print(result["prompt"]["system_prompt"])

    print("\n========== USER PROMPT ==========")
    print(result["prompt"]["user_prompt"])

print("\n========== RESULT ==========")
print(result["message"])

print("\nRAG test completed!")
