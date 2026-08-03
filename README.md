# ArchivAgent – Academic Knowledge Explorer

**ArchivAgent** is a browser-based Retrieval-Augmented Generation (RAG) system for academic literature. It ingests DBLP XML archives, indexes them with ChromaDB and OpenAI embeddings, and lets you query, explore knowledge graphs, and view publication trends.

## Features
- **Ingest** DBLP `.xml.gz` files via drag-and-drop or upload.
- **Ask questions** – get answers with source citations.
- **Knowledge Graph** – visualize authors, papers, and venues as an interactive network.
- **Trends** – see publication counts per year.

## Tech Stack
- **Backend**: FastAPI + Uvicorn
- **Vector DB**: ChromaDB with OpenAI `text-embedding-3-small`
- **LLM**: OpenAI `gpt-4o-mini`
- **Frontend**: Tailwind CSS + vis.js + Chart.js

## Setup

1. Clone the repository:
   ```bash
   git clone https://github.com/ronincodex/archivagent.git
   cd archivagent
conda create -n archivagent python=3.13 -y
conda activate archivagent
pip install -r requirements.txt

export OPENAI_API_KEY="your-key-here"

uvicorn app:app --reload --host 0.0.0.0 --port 8000


---

### 2.12 `render.yaml` – Deployment Configuration

```bash
vim render.yaml

services:
  - type: web
    name: archivagent
    runtime: python
    repo: https://github.com/ronincodex/archivagent
    plan: free
    envVars:
      - key: OPENAI_API_KEY
        sync: false
    buildCommand: pip install -r requirements.txt
    startCommand: uvicorn app:app --host 0.0.0.0 --port $PORT
