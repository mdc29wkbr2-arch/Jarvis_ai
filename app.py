
import os

from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import FileResponse
from pydantic import BaseModel, Field
from google import genai

app = FastAPI(title="JARVIS AI")

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=False,
    allow_methods=["GET", "POST"],
    allow_headers=["Content-Type"],
)

MODEL_NAME = "gemini-3.5-flash-lite"


class ChatRequest(BaseModel):
    message: str = Field(min_length=1, max_length=8000)


@app.get("/")
def home():
    if not os.path.exists("index.html"):
        raise HTTPException(
            status_code=404,
            detail="index.html is missing."
        )
    return FileResponse("index.html")


@app.get("/health")
def health():
    return {
        "status": "ok",
        "service": "JARVIS",
        "model": MODEL_NAME
    }


@app.post("/api/chat")
@app.post("/chat")
def chat(req: ChatRequest):
    api_key = os.getenv("GEMINI_API_KEY")

    if not api_key:
        raise HTTPException(
            status_code=503,
            detail="GEMINI_API_KEY is missing in Render."
        )

    try:
        client = genai.Client(api_key=api_key)

        result = client.models.generate_content(
            model=MODEL_NAME,
            contents=(
                "You are JARVIS, a smart and friendly personal AI assistant. "
                "Help with coding, studying, planning and everyday tasks. "
                "Give clear and useful answers.\n\n"
                + req.message
            )
        )

        answer = result.text

        return {
            "reply": answer or "I could not generate a response.",
            "response": answer or "I could not generate a response.",
            "model": MODEL_NAME,
            "status": "success"
        }

    except Exception as error:
        print("Gemini error:", repr(error))
        raise HTTPException(
            status_code=502,
            detail=f"Gemini request failed: {str(error)}"
        )
