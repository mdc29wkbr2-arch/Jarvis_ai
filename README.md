# JARVIS AI Starter

## Files
- `index.html`: mobile-friendly JARVIS interface, browser speech input/output, local task list.
- `app.py`: FastAPI backend; keeps the OpenAI API key on the server.
- `requirements.txt`: Python dependencies.
- `render.yaml`: Render deployment configuration.

## Deploy from an iPad
1. Create a GitHub repository named `jarvis-ai` (public is easiest for free static/code hosting; do not put secrets in it).
2. Add these four files at the repository root.
3. Create a Render account and choose New > Blueprint, then connect the repository.
4. In the Render service environment settings, add `OPENAI_API_KEY` with your secret key. Never commit it to GitHub or put it in `index.html`.
5. Deploy. Open the service URL and check `/health`; it should return `{"status":"ok","service":"JARVIS"}`.
6. Open the main service URL on iPad/iPhone Safari. Allow microphone access when asked.

## Notes
- API usage is billed separately from ChatGPT. Set a usage budget/limits in your API account.
- Browser speech recognition support varies. The interface has text input as a fallback.
- Female voice is selected from voices installed/provided by the device; the exact voice varies by iOS/browser.
- This starter is foreground voice interaction, not guaranteed always-on wake-word listening.
- Tasks are stored in that browser's local storage and are not synced between devices yet.
- The AI can answer and draft; it does not yet have permissions or integrations to send email, operate apps, or control the device.
- GitHub Pages only hosts static files and cannot run this Python backend. Deploy the backend on a Python-capable host.
