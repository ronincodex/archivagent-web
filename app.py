import os
import json
from fastapi import FastAPI, File, UploadFile, HTTPException, BackgroundTasks
from fastapi.staticfiles import StaticFiles
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel
from typing import List, Optional, Dict, Any

from src.ingestion.parser import DBLPStreamParser, PaperRecord
from src.vector_db.client import VectorStore
from src.agent.rag import RAGAgent
from src.graph.builder import build_graph
from src.metrics.trends import get_year_trends

app = FastAPI(title="ArchivAgent", description="Academic Knowledge Explorer")

# Enable CORS
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_methods=["*"],
    allow_headers=["*"],
)

# Mount static files
app.mount("/static", StaticFiles(directory="static"), name="static")

# Initialize global objects
vector_store = None
rag_agent = None
last_papers = []

class QueryRequest(BaseModel):
    question: str
    top_k: int = 5

class QueryResponse(BaseModel):
    answer: str
    sources: List[Dict[str, Any]]
    context: str   # <-- now required

@app.on_event("startup")
def startup_event():
    global vector_store, rag_agent
    vector_store = VectorStore()
    rag_agent = RAGAgent()
    print("✅ ArchivAgent initialized with OpenAI embeddings")

@app.get("/")
def root():
    from fastapi.responses import RedirectResponse
    return RedirectResponse(url="/static/index.html")

@app.post("/ingest")
async def ingest_file(background_tasks: BackgroundTasks, file: UploadFile = File(...)):
    # Remove strict .xml.gz check – accept any file
    # Optionally log a warning
    if not file.filename.endswith('.xml.gz'):
        print(f"⚠️  Uploaded file '{file.filename}' does not end with .xml.gz – will attempt to parse anyway.")
    
    # Save file temporarily
    temp_path = f"/tmp/{file.filename}"
    try:
        content = await file.read()
        with open(temp_path, "wb") as f:
            f.write(content)
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Failed to save file: {str(e)}")
    
    # Process in background
    background_tasks.add_task(process_ingestion, temp_path)
    return {"status": "started", "message": "Ingestion started in background"}

def process_ingestion(file_path: str):
    """Background task to process ingestion."""
    global vector_store
    try:
        parser = DBLPStreamParser(file_path, batch_size=100)
        for batch in parser.parse_stream():
            if not batch:
                break
            documents = []
            metadata = []
            ids = []
            for record in batch:
                doc_text = f"Title: {record.title}\nAuthors: {', '.join(record.authors)}\nVenue: {record.venue}\nCategory: {record.category}\nYear: {record.year}"
                documents.append(doc_text)
                metadata.append({
                    "title": record.title,
                    "authors": ", ".join(record.authors),
                    "venue": record.venue,
                    "year": record.year,
                    "category": record.category
                })
                import hashlib
                uid = hashlib.md5(f"{record.title}{record.year}".encode()).hexdigest()
                ids.append(f"doc_{uid}")
            vector_store.upsert(documents=documents, metadata=metadata, ids=ids)
        print(f"✅ Ingestion complete. Total documents: {vector_store.count()}")
    except Exception as e:
        print(f"❌ Ingestion error: {e}")
        import traceback
        traceback.print_exc()
    finally:
        if os.path.exists(file_path):
            os.remove(file_path)

@app.post("/query", response_model=QueryResponse)
async def query(req: QueryRequest):
    """Query the RAG agent."""
    global rag_agent, last_papers
    if not rag_agent:
        raise HTTPException(status_code=503, detail="Agent not initialized")
    
    result = rag_agent.answer(req.question)
    # Ensure the response always has a 'context' field
    if 'context' not in result:
        result['context'] = ''
    # Store sources for graph/trends
    last_papers = result.get('sources', [])
    return result

@app.get("/graph")
async def get_graph():
    """Return knowledge graph from last query."""
    global last_papers
    if not last_papers:
        return {"nodes": [], "edges": []}
    graph_data = build_graph(last_papers)
    return graph_data

@app.get("/trends")
async def get_trends():
    """Return year trends from last query."""
    global last_papers
    if not last_papers:
        return []
    trends = get_year_trends(last_papers)
    return trends
