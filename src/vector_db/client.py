import os
import chromadb
import openai
from chromadb.utils.embedding_functions import OpenAIEmbeddingFunction
from typing import List, Dict, Any, Optional

class VectorStore:
    def __init__(self, collection_name: str = "dblp", persist_directory: str = "./chroma_db"):
        self.persist_directory = persist_directory
        self.client = chromadb.PersistentClient(path=persist_directory)
        self.collection_name = collection_name
        
        # Use OpenAI embeddings
        self.embedding_function = OpenAIEmbeddingFunction(
            api_key=os.getenv("OPENAI_API_KEY"),
            model_name="text-embedding-3-small"
        )
        
        # Get or create collection
        self.collection = self.client.get_or_create_collection(
            name=collection_name,
            embedding_function=self.embedding_function
        )
    
    def add_documents(self, documents: List[str], metadata: List[Dict[str, Any]], ids: List[str]):
        """Add documents with their embeddings to the collection."""
        if not documents:
            return
        self.collection.add(
            documents=documents,
            metadatas=metadata,
            ids=ids
        )
    
    def query(self, query_text: str, top_k: int = 5) -> List[Dict[str, Any]]:
        """Query the collection for similar documents."""
        results = self.collection.query(
            query_texts=[query_text],
            n_results=top_k
        )
        # Format results
        formatted = []
        if results['documents'] and len(results['documents']) > 0:
            for i, doc in enumerate(results['documents'][0]):
                formatted.append({
                    'text': doc,
                    'metadata': results['metadatas'][0][i] if results['metadatas'] else {},
                    'id': results['ids'][0][i] if results['ids'] else None
                })
        return formatted
    
    def count(self) -> int:
        return self.collection.count()
    
    def upsert(self, documents: List[str], metadata: List[Dict[str, Any]], ids: List[str]):
        """Upsert (update or insert) documents."""
        if not documents:
            return
        self.collection.upsert(
            documents=documents,
            metadatas=metadata,
            ids=ids
        )
