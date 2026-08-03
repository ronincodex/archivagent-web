import os
import openai
from typing import List, Dict, Any
from src.vector_db.client import VectorStore

class RAGAgent:
    def __init__(self, collection_name: str = "dblp", top_k: int = 5):
        self.db = VectorStore(collection_name=collection_name)
        self.top_k = top_k
        openai.api_key = os.getenv("OPENAI_API_KEY")
    
    def answer(self, question: str) -> Dict[str, Any]:
        """Answer a question using RAG."""
        # 1. Retrieve relevant documents
        results = self.db.query(question, top_k=self.top_k)
        
        if not results:
            return {
                "answer": "I could not find any relevant documents in the archive.",
                "sources": []
            }
        
        # 2. Build context
        context_parts = []
        sources = []
        for i, res in enumerate(results):
            context_parts.append(f"Document {i+1}: {res['text']}")
            sources.append({
                "id": res['id'],
                "metadata": res['metadata']
            })
        context = "\n\n---\n\n".join(context_parts)
        
        # 3. Build system prompt
        system_prompt = f"""You are a precise archiving assistant. Answer the user's question based strictly on the provided CONTEXT.

Do NOT hallucinate or invent information. If the answer is not in the context, say "I don't have that information."

CONTEXT:
{context}
"""
        # 4. Call OpenAI
        client = openai.OpenAI(api_key=os.getenv("OPENAI_API_KEY"))
        response = client.chat.completions.create(
            model="gpt-4o-mini",
            messages=[
                {"role": "system", "content": system_prompt},
                {"role": "user", "content": question}
            ],
            temperature=0.3
        )
        
        return {
            "answer": response.choices[0].message.content,
            "sources": sources,
            "context": context
        }
