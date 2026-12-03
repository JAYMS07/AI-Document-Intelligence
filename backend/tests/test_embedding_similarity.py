
from app.services.embedding import embedding_service


# Test sentences
sentence_1 = "Employees receive 20 annual leave days."

sentence_2 = "Staff members are entitled to 20 days of yearly vacation."

sentence_3 = "The company uses Python for backend development."


# Generate embeddings
embedding_1 = embedding_service.generate_embedding(sentence_1)
embedding_2 = embedding_service.generate_embedding(sentence_2)
embedding_3 = embedding_service.generate_embedding(sentence_3)


# Calculate cosine similarity
def cosine_similarity(vector_a, vector_b):
    dot_product = sum(a * b for a, b in zip(vector_a, vector_b))

    magnitude_a = sum(a * a for a in vector_a) ** 0.5
    magnitude_b = sum(b * b for b in vector_b) ** 0.5

    return dot_product / (magnitude_a * magnitude_b)


# Compare sentences
similarity_1_2 = cosine_similarity(embedding_1, embedding_2)
similarity_1_3 = cosine_similarity(embedding_1, embedding_3)


# Display results
print("\n========== KNOWBASE SIMILARITY TEST ==========")

print("\nSentence 1:")
print(sentence_1)

print("\nSentence 2:")
print(sentence_2)

print("\nSentence 3:")
print(sentence_3)

print("\nSimilarity between sentence 1 and 2:")
print(round(similarity_1_2, 4))

print("\nSimilarity between sentence 1 and 3:")
print(round(similarity_1_3, 4))

print("\nSimilarity test completed!")
