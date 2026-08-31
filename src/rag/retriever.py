from langchain_community.vectorstores import FAISS
from langchain_huggingface import HuggingFaceEndpointEmbeddings
from langchain_core.documents import Document
from dotenv import load_dotenv
import json
import os

load_dotenv()

class RagRetriever:
    def __init__(self, knowledge_path=None, index_dir=None, model_name=None):
        self.knowledge_path = knowledge_path or os.getenv("RAG_KNOWLEDGE_PATH", "data/processed/rag_knowledge.json")
        self.index_dir = index_dir or os.getenv("RAG_INDEX_DIR", "model/faiss_index")
        self.model_name = model_name or os.getenv("RAG_EMBEDDING_MODEL", "sentence-transformers/all-MiniLM-L6-v2")

        self.embeddings = HuggingFaceEndpointEmbeddings(
            model=self.model_name,
            huggingfacehub_api_token=os.getenv("HUGGINGFACEHUB_API_TOKEN")
        )
        self.vectorstore = None


    def _load_documents(self):
        with open(self.knowledge_path, "r") as f:
            cases = json.load(f)
        return [
            Document(page_content=c["text"], metadata={"id": c["id"], "source": c["source"]})
            for c in cases
        ]

    def build_index(self):
        documents = self._load_documents()
        self.vectorstore = FAISS.from_documents(documents, self.embeddings)
        self.vectorstore.save_local(self.index_dir)
        print(f"Built and saved FAISS index with {len(documents)} documents")

    def load_index(self):
        self.vectorstore = FAISS.load_local(
            self.index_dir, self.embeddings, allow_dangerous_deserialization=True
        )
        print("Loaded FAISS index")

    def search(self, query_text: str, k: int = 3) -> list[dict]:
        results = self.vectorstore.similarity_search(query_text, k=k)
        return [{"text": doc.page_content, **doc.metadata} for doc in results]