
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


def get_client():
    key = os.getenv("GEMINI_API_KEY")
    if not key:
        raise HTTPException(
            status_code=503,
            detail="GEMINI_API_KEY is missing in Render."
        )
    return genai.Client(api_key=key)


def get_available_models(client):
    models = list(client.models.list())

    available = []

    for model in models:
        name = getattr(model, "name", None)
        actions = getattr(model, "supported_actions", None) or []

        if not name:
            continue

        if actions and not any(
            "generateContent" in action for action in actions
        ):
            continue

        clean_name = name.replace("models/", "", 1)

        if "flash" in clean_name.lower():
            available.append(clean_name)

    return available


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
    return {"status": "ok", "service": "JARVIS"}


@app.get("/api/models")
def models():
    try:
        client = get_client()
        available = get_available_models(client)

        return {
            "status": "ok",
            "available_models": available,
            "count": len(available)
        }

    except Exception as error:
        print("Model listing error:", repr(error))
        raise HTTPException(
            status_code=502,
            detail=f"Could not list Gemini models: {str(error)}"
        )


@app.post("/api/chat")
@app.post("/chat")
def chat(req: ChatRequest):
    try:
        client = get_client()
        available = get_available_models(client)

        if not available:
            raise HTTPException(
                status_code=503,
                detail="No Flash models supporting text generation were found."
            )

        model = available[0]

        result = client.models.generate_content(
            model=model,
            contents=(
                "You are JARVIS, a helpful personal AI assistant. "
                "Help with studying, coding, planning and everyday tasks. "
                "Give clear, practical answers.\n\n"
                + req.message
            )
        )

        answer = result.text

        if not answer:
            answer = "Sorry, I couldn't generate a response."

        return {
            "reply": answer,
            "response": answer,
            "model": model,
            "status": "success"
        }

    except HTTPException:
        raise

    except Exception as error:
        print("Gemini request error:", repr(error))
        raise HTTPException(
            status_code=502,
            detail=f"Gemini request failed: {str(error)}"
        )
