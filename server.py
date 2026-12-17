import os
import shutil
import uvicorn
from typing import List, Dict, Any
from fastapi import FastAPI, UploadFile, File, BackgroundTasks, HTTPException
from fastapi.responses import FileResponse
from fastapi.staticfiles import StaticFiles
from pydantic import BaseModel
from google import genai
from google.genai import types
from dotenv import load_dotenv

from ingest import process_pdf, reset_knowledge_base, INGEST_STATE
from query import ask_question, get_database_stats

load_dotenv()
gemini_client = genai.Client(api_key=os.getenv("GEMINI_API_KEY"))

app = FastAPI(title="DocuVision • Multi-Modal RAG")

os.makedirs("extracted_images", exist_ok=True)
os.makedirs("uploaded_pdfs", exist_ok=True)

app.mount("/extracted_images", StaticFiles(directory="extracted_images"), name="extracted_images")


class QueryRequest(BaseModel):
    question: str
    min_similarity: float = 15.0
    history: List[Dict[str, Any]] = []


@app.get("/")
def serve_home():
    return FileResponse("index.html")


@app.get("/api/stats")
def api_stats():
    stats = get_database_stats()
    stats["indexing"] = INGEST_STATE["indexing"]
    stats["progress_msg"] = INGEST_STATE["progress_msg"]
    if INGEST_STATE["active_file"]:
        stats["active_file"] = INGEST_STATE["active_file"]
    return stats


@app.post("/api/reset")
def api_reset():
    reset_knowledge_base()
    return {"status": "cleared"}


@app.post("/api/upload")
async def api_upload(background_tasks: BackgroundTasks, file: UploadFile = File(...)):
    # Immediately wipe previous PDF memory before saving and indexing the new PDF
    reset_knowledge_base()

    safe_filename = os.path.basename(file.filename or "document.pdf")
    save_path = os.path.join("uploaded_pdfs", safe_filename)
    with open(save_path, "wb") as buffer:
        shutil.copyfileobj(file.file, buffer)

    INGEST_STATE["indexing"] = True
    INGEST_STATE["active_file"] = safe_filename
    INGEST_STATE["progress_msg"] = f"Starting {safe_filename}..."
    background_tasks.add_task(process_pdf, save_path, safe_filename)

    return {
        "status": "started",
        "filename": safe_filename
    }


@app.post("/api/ask")
def api_ask(req: QueryRequest):
    try:
        answer, sources = ask_question(
            question=req.question,
            history=req.history,
            top_k=6,
            min_similarity=req.min_similarity
        )
        return {
            "answer": answer,
            "sources": sources
        }
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@app.post("/api/transcribe")
async def api_transcribe(audio: UploadFile = File(...)):
    """Fallback voice transcription using Gemini when browser Speech API is unavailable."""
    try:
        audio_bytes = await audio.read()
        mime = audio.content_type or "audio/webm"
        response = gemini_client.models.generate_content(
            model="gemini-3.5-flash-lite",
            contents=[
                "Transcribe this spoken user query accurately into plain text. Return only the transcribed words.",
                types.Part.from_bytes(data=audio_bytes, mime_type=mime)
            ]
        )
        return {"text": (response.text or "").strip()}
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Voice transcription failed: {e}")


if __name__ == "__main__":
    port = int(os.getenv("PORT", 8000))
    uvicorn.run("server:app", host="0.0.0.0", port=port, reload=False)
