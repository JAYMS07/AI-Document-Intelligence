
from app.services.embedding import embedding_service


text = "Employees receive 20 annual leave days."

embedding = embedding_service.generate_embedding(text)

print("\n========== KNOWBASE EMBEDDING TEST ==========")

print("\nOriginal text:")
print(text)

print("\nEmbedding dimensions:")
print(len(embedding))

print("\nFirst 10 embedding values:")
print(embedding[:10])

print("\nEmbedding generation successful!")
