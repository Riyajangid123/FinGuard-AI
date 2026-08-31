from src.rag.retriever import RagRetriever

retriever = RagRetriever()
retriever.build_index()
print("saved embeddings!")