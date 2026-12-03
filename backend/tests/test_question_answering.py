
from app.services.question_answering import question_answering_service


print("\n========== KNOWBASE RAG + GEMINI TEST ==========")

question = "What programming and database technologies does the applicant know?"

result = question_answering_service.answer_question(
    question=question,
    workspace_id=1,
    top_k=3
)

print("\nQUESTION:")
print(result["question"])

print("\nWORKSPACE:")
print(result["workspace_id"])

print("\n========== AI GENERATED ANSWER ==========")
print(result["answer"])

print("\n========== DOCUMENT SOURCES ==========")

for source in result["sources"]:
    print("\nSource:", source["source_number"])
    print("Document:", source["document_name"])
    print("Document ID:", source["document_id"])
    print("Chunk Index:", source["chunk_index"])
    print("Distance:", round(source["distance"], 4))

print("\nTotal sources:", result["total_sources"])

print("\nKnowBase source reference test completed!")
