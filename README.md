# USER ZERO: the AI that becomes your worst customer
**Problem:** scripted tests miss confusion, silent buttons and broken mobile layouts.
**Solution:** personas explore a site in a real browser and report problems with screenshots.

```mermaid
flowchart LR
UI[Dashboard]-->API[FastAPI]-->Agent-->PW[Playwright]-->Site
Agent<-->Gemini
API-->Report
```
## Run
    pip install -r requirements.txt && playwright install chromium
    export GEMINI_API_KEY=your_key   # omit for scripted, non-AI fallback
    ALLOW_LOCAL=1 uvicorn main:app
Open http://localhost:8000 (demo site at /demo). Set ALLOW_LOCAL only on your own machine.

Optional: `GEMINI_MODEL`. API: `POST /api/scans {url, persona}`, `GET /api/scans/{id}`. API docs: /docs.

## Limits
Results are held in memory. Non-GET requests are blocked, but a GET request can still change data on a badly built site: scan only sites you own. The address check is basic, so harden it before wide public use.

