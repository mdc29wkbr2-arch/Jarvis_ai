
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


class ChatRequest(BaseModel):
    message: str = Field(min_length=1, max_length=8000)


@app.get("/")
def home():
    if not os.path.exists("index.html"):
        raise HTTPException(
            status_code=404,
            detail="index.html is missing from the project."
        )
    return FileResponse("index.html")


@app.get("/health")
def health():
    return {
        "status": "ok",
        "service": "JARVIS",
        "ai": "Gemini"
    }


def ask_gemini(message: str):
    api_key = os.getenv("GEMINI_API_KEY")

    if not api_key:
        raise HTTPException(
            status_code=503,
            detail="GEMINI_API_KEY is missing in Render."
        )

    try:
        client = genai.Client(api_key=api_key)

        result = client.models.generate_content(
            model="gemini-2.5-flash",
            contents=(
                "You are JARVIS, a capable, intelligent, friendly "
                "personal AI assistant. Help with studying, coding, "
                "planning, research and everyday tasks. "
                "Use clear and practical language. "
                "Be honest about your limitations.\n\n"
                + message
            )
        )

        answer = result.text

        if not answer:
            return "Sorry, I couldn't generate a response."

        return answer

    except Exception as error:
        print("Gemini error:", type(error).__name__, str(error))

        raise HTTPException(
            status_code=502,
            detail=f"Gemini request failed: {type(error).__name__}"
        )


@app.post("/api/chat")
@app.post("/chat")
def chat(req: ChatRequest):
    answer = ask_gemini(req.message)

    return {
        "reply": answer,
        "response": answer,
        "status": "success"
    }

