
import os
from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel
from google import genai

app = FastAPI(title="JARVIS AI")

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_methods=["*"],
    allow_headers=["*"],
)

class ChatRequest(BaseModel):
    message: str

class ChatResponse(BaseModel):
    reply: str
    response: str
    status: str

@app.get("/")
def home():
    return {"status": "JARVIS is running"}

@app.get("/health")
def health():
    return {"status": "healthy"}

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
                "You are JARVIS, a helpful personal AI assistant. "
                "Be intelligent, calm, friendly and practical. "
                "Help with study, coding, planning and everyday tasks. "
                "Be honest about your limitations.\n\n"
                + message
            )
        )

        return result.text or "I could not generate a response."

    except HTTPException:
        raise
    except Exception as error:
        print("Gemini error:", str(error))
        raise HTTPException(
            status_code=502,
            detail="Gemini request failed. Check API key, model and quota."
        )

@app.post("/chat")
@app.post("/api/chat")
def chat(req: ChatRequest):
    answer = ask_gemini(req.message)
    return {
        "reply": answer,
        "response": answer,
        "status": "success"
    }
