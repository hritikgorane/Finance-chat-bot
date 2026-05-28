from fastapi import FastAPI, UploadFile, File
from fastapi.middleware.cors import CORSMiddleware
import shutil
import uuid
import json
from pathlib import Path

from src.ingestion.pdf_loader import load_pdf
from src.ingestion.text_splitter import split_text
from src.ingestion.embed_store import store_embeddings
from src.retrieval.query_search import search_docs
from src.llm.response_generator import generate_answer

app = FastAPI()

# CORS FIX (IMPORTANT)
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

DATA_DIR = Path("data")
DATA_DIR.mkdir(exist_ok=True)

# ── Persistent state file ──────────────────────────
STATE_FILE = DATA_DIR / "state.json"

def save_state(doc_id: str, filename: str):
    STATE_FILE.write_text(json.dumps({"doc_id": doc_id, "filename": filename}))

def load_state() -> dict:
    if STATE_FILE.exists():
        try:
            return json.loads(STATE_FILE.read_text())
        except Exception:
            return {}
    return {}

# Restore state on server startup
_state = load_state()
current_doc_id = _state.get("doc_id")


# 🔹 HEALTH CHECK
@app.get("/health")
async def health():
    state = load_state()
    return {
        "status": "ok",
        "model": "rag-v1",
        "loaded_file": state.get("filename")   # frontend uses this to restore UI
    }


# 🔹 INGEST PDF
@app.post("/ingest")
async def ingest(file: UploadFile = File(...)):
    global current_doc_id

    file_path = DATA_DIR / file.filename

    with open(file_path, "wb") as buffer:
        shutil.copyfileobj(file.file, buffer)

    # Pipeline
    text = load_pdf(file_path)
    chunks = split_text(text)

    doc_id = str(uuid.uuid4())
    store_embeddings(chunks, doc_id)

    current_doc_id = doc_id

    # ✅ Persist so state survives server restarts
    save_state(doc_id, file.filename)

    return {"status": "success", "doc_id": doc_id, "filename": file.filename}


# 🔹 ASK QUESTION
@app.post("/ask")
async def ask(data: dict):
    global current_doc_id

    question = data.get("question")

    # Re-load from disk in case server restarted mid-session
    if not current_doc_id:
        state = load_state()
        current_doc_id = state.get("doc_id")

    if not current_doc_id:
        return {"answer": "No document uploaded."}

    docs = search_docs(question, current_doc_id)
    answer = generate_answer(question, docs)

    return {"answer": answer}


# -----------------------------
# RUN SERVER
# -----------------------------
if __name__ == "__main__":
    import uvicorn

    print("\n" + "=" * 60)
    print("🚀 Starting Custom RAG API Server")
    print("=" * 60)
    print("\n📡 Server running at:")
    print("   http://localhost:8000")
    print("   http://localhost:8000/docs")
    print("\n💡 Endpoints:")
    print("   GET  /health - Health check + loaded file info")
    print("   POST /ingest - Upload PDF")
    print("   POST /ask    - Ask questions")
    print("\n" + "=" * 60 + "\n")

    uvicorn.run(
        app,
        host="0.0.0.0",
        port=8000,
        log_level="info"
    )