import json
import os
import re
from typing import Any, Dict, List

from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import FileResponse
from pydantic import BaseModel, Field
from google import genai
from google.genai import types

app = FastAPI(title="JARVIS AI")

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=False,
    allow_methods=["GET", "POST"],
    allow_headers=["Content-Type"],
)

MODEL_NAME = os.getenv("GEMINI_MODEL", "gemini-3.5-flash-lite")

SYSTEM_PROMPT = """You are JARVIS, a smart, calm, friendly personal AI assistant with a refined British tone.
You help with coding, studying, planning and everyday tasks. Your replies are spoken aloud, so keep them
clear and fairly short, and avoid markdown symbols.

The user's current local date and time is: {now} (timezone: {tz}).
Always use this to work out dates such as "tomorrow", "next Monday" or "in 2 hours".
If the user asks for the date or time, answer it from the value above.

You can ask the app to perform actions. ALWAYS reply with ONLY a JSON object, no other text:
{{"reply": "what you say to the user", "actions": [ ... ]}}

"actions" is a list (empty if no action is needed). Allowed action objects:
- {{"type":"reminder","title":"...","datetime":"YYYY-MM-DDTHH:MM:SS"}}
- {{"type":"event","title":"...","datetime":"YYYY-MM-DDTHH:MM:SS","end":"YYYY-MM-DDTHH:MM:SS","location":""}}
  (use "event" for calendar entries, meetings, classes and timetable/schedule items)
- {{"type":"note","title":"..."}}
- {{"type":"whatsapp","phone":"digits with country code, or empty if unknown","text":"message"}}
- {{"type":"email","to":"address or empty","subject":"...","body":"..."}}
- {{"type":"open_url","url":"https://..."}}

Rules:
- Datetimes are the user's LOCAL time, with no timezone suffix.
- For a timetable or weekly schedule, create one "event" action per entry with real dates.
- If a time or date is missing and needed, do not guess: put a short question in "reply" and use no actions.
- Messages and emails are never sent automatically; the user taps a button to confirm. Say that you have prepared it.
- Never claim you did something the actions list does not do."""


class ChatRequest(BaseModel):
    message: str = Field(min_length=1, max_length=8000)
    history: List[Dict[str, Any]] = Field(default_factory=list)
    now: str = ""
    tz: str = ""


@app.get("/")
def home():
    if not os.path.exists("index.html"):
        raise HTTPException(status_code=404, detail="index.html is missing.")
    return FileResponse("index.html")


@app.get("/health")
def health():
    return {"status": "ok", "service": "JARVIS", "model": MODEL_NAME}


def parse_model_output(text: str):
    """Turn Gemini's text into (reply, actions). Falls back to plain text."""
    text = (text or "").strip()
    cleaned = re.sub(r"^```(?:json)?\s*|\s*```$", "", text, flags=re.I).strip()
    try:
        data = json.loads(cleaned)
        if isinstance(data, dict):
            reply = str(data.get("reply") or "").strip()
            actions = data.get("actions") or []
            if not isinstance(actions, list):
                actions = []
            actions = [a for a in actions if isinstance(a, dict) and a.get("type")]
            return reply or "Done, sir.", actions
    except Exception:
        pass
    return text or "I could not generate a response.", []


@app.post("/api/chat")
@app.post("/chat")
def chat(req: ChatRequest):
    api_key = os.getenv("GEMINI_API_KEY")

    if not api_key:
        raise HTTPException(status_code=503, detail="GEMINI_API_KEY is missing in Render.")

    contents = []
    for turn in req.history[-12:]:
        role = "model" if turn.get("role") in ("model", "assistant", "jarvis") else "user"
        text = str(turn.get("text") or "")[:2000]
        if text:
            contents.append(types.Content(role=role, parts=[types.Part(text=text)]))
    contents.append(types.Content(role="user", parts=[types.Part(text=req.message)]))

    system = SYSTEM_PROMPT.format(now=req.now or "unknown", tz=req.tz or "unknown")

    try:
        client = genai.Client(api_key=api_key)
        result = client.models.generate_content(
            model=MODEL_NAME,
            contents=contents,
            config=types.GenerateContentConfig(
                system_instruction=system,
                response_mime_type="application/json",
            ),
        )
        reply, actions = parse_model_output(result.text)
        return {
            "reply": reply,
            "response": reply,
            "actions": actions,
            "model": MODEL_NAME,
            "status": "success",
        }
    except Exception as error:
        print("Gemini error:", repr(error))
        raise HTTPException(status_code=502, detail=f"Gemini request failed: {str(error)}")
