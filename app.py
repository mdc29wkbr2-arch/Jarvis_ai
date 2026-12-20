import os
from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import FileResponse
from pydantic import BaseModel, Field
from openai import OpenAI

app = FastAPI(title="JARVIS AI")
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],  # For production, restrict this to your deployed site URL.
    allow_credentials=False,
    allow_methods=["GET", "POST"],
    allow_headers=["Content-Type"],
)

class ChatRequest(BaseModel):
    message: str = Field(min_length=1, max_length=8000)

@app.get("/")
def home():
    return FileResponse("index.html")

@app.get("/health")
def health():
    return {"status": "ok", "service": "JARVIS"}

@app.post("/api/chat")
def chat(req: ChatRequest):
    api_key = os.getenv("OPENAI_API_KEY")
    if not api_key:
        raise HTTPException(status_code=503, detail="Server owner has not configured OPENAI_API_KEY.")
    try:
        client = OpenAI(api_key=api_key)
        response = client.responses.create(
            model=os.getenv("OPENAI_MODEL", "gpt-6.3-astra"),
            instructions=(
                "You are JARVIS, a capable, calm, respectful personal AI assistant. "
                "Use clear, practical language. Help with study, programming, planning, "
                "research, writing and problem solving. Be honest about limitations. "
                "Never claim to have performed an external action unless a connected tool "
                "actually completed it. Ask before consequential actions."
            ),
            input=req.message,
        )
        return {"reply": response.output_text}
    except Exception as exc:
        # Avoid returning secrets or internal stack traces to the browser.
        raise HTTPException(status_code=502, detail=f"AI request failed: {type(exc).__name__}") from exc
