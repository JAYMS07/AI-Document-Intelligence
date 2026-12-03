
# from sentence_transformers import SentenceTransformer


# class EmbeddingService:

#     def __init__(self):
#         self.model_name = "all-MiniLM-L6-v2"
#         self.model = SentenceTransformer(self.model_name)

#     def generate_embedding(self, text: str):
#         if not text or not text.strip():
#             raise ValueError("Text cannot be empty.")

#         embedding = self.model.encode(
#             text,
#             normalize_embeddings=True
#         )

#         return embedding.tolist()

#     def generate_embeddings(self, texts: list[str]):
#         if not texts:
#             return []

#         if any(not text.strip() for text in texts):
#             raise ValueError("Texts cannot contain empty strings.")

#         embeddings = self.model.encode(
#             texts,
#             normalize_embeddings=True
#         )

#         return embeddings.tolist()


# # Create embedding service
# embedding_service = EmbeddingService()
