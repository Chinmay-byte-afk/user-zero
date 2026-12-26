<p align="center"><img src="banner.svg" alt="USER ZERO: the AI that becomes your worst customer" width="100%"></p>

<p align="center">
<img src="https://img.shields.io/badge/Python-FastAPI-38e8ff?style=for-the-badge" alt="Python and FastAPI">
<img src="https://img.shields.io/badge/Browser-Playwright-ff3d81?style=for-the-badge" alt="Playwright">
<img src="https://img.shields.io/badge/AI-Gemini-ffd34e?style=for-the-badge" alt="Gemini">
</p>

> ### Your tests pass. Your users still rage-quit.
> USER ZERO opens your site in a real browser, acts like your most difficult visitor and brings back screenshots of where it all went wrong.

## 💥 Problem
Automated tests check that code works as written. They often miss vague labels, buttons that seem to do nothing and layouts that break on phones.

## 🧠 Solution
Choose a persona and enter a URL. An agent inspects the page, picks an action, performs it with Playwright, checks what changed and records problems.

## ✨ Features
- Live view of the current page, action, reasoning, history and progress
- Issues ranked Critical to Low, each with a fix, confidence score, steps and screenshot
- Automatic checks for horizontal overflow, unlabelled fields, script errors and clicks with no visible effect
- A demo site with deliberately planted problems at `/demo`
- A clearly labelled fallback mode when no API key is set

## Meet your worst customers
| Persona | What they would say | What they do |
|---|---|---|
| 🌀 **Confused** | *"Where am I?"* | Misreads vague labels and gets lost |
| ⚡ **Impatient** | *"Why is nothing happening?!"* | Double-clicks and wants instant feedback |
| 🧓 **Non-tech-savvy** | *"What does omnichannel mean?"* | Struggles with jargon and icons |
| 🔍 **Curious** | *"What if I press this?"* | Tries unusual paths and hidden controls |
| 📱 **Mobile-first** | *"Why is it cut off?"* | Browses on a 375 px screen |

Apart from double-clicking and screen size, persona behaviour depends on the Gemini agent.

## 🏗️ Architecture
```mermaid
flowchart LR
    U[Dashboard] -->|start and poll| A[FastAPI]
    A --> G[Agent loop]
    G -->|page state| M[Gemini]
    M -->|next action and issue| G
    G --> P[Playwright Chromium]
    P --> S[Target website]
    G --> R[Issues and screenshots]
    R --> A
```

Each scan runs up to 8 steps: read the page, decide, act, compare, record.

## 🧰 Tech stack
- **Backend:** Python, FastAPI, Playwright, HTTPX
- **AI:** Gemini API
- **Frontend:** HTML, CSS and JavaScript
- **Deployment:** Dockerfile included

## 🚀 Getting started
You need Python 3 and Git.

```bash
git clone https://github.com/Chinmay-byte-afk/user-zero.git
cd user-zero
pip install -r requirements.txt
python -m playwright install chromium
```

Run in Git Bash, macOS or Linux:
```bash
export GEMINI_API_KEY=your_key
ALLOW_LOCAL=1 python -m uvicorn main:app
```

Run in Windows PowerShell:
```powershell
$env:GEMINI_API_KEY="your_key"
$env:ALLOW_LOCAL="1"
python -m uvicorn main:app
```

Open http://localhost:8000.

## ⚙️ Configuration
| Variable | Purpose |
|---|---|
| `GEMINI_API_KEY` | Enables the AI agent. Without it, only scripted button checks run |
| `GEMINI_MODEL` | Model name, default `gemini-flash-latest` |
| `ALLOW_LOCAL` | Set to `1` to scan local addresses. Use only on your own machine |

## 🔌 API
| Method | Path | Description |
|---|---|---|
| POST | `/api/scans` | Start a scan with `{"url": "...", "persona": "confused"}` |
| GET | `/api/scans/{id}` | Status, progress, history, issues and screenshots |

Personas: `confused`, `impatient`, `novice`, `curious`, `mobile`. Interactive docs are at `/docs`.

## 🛡️ Safety
Non-GET requests are blocked, private addresses are refused by default and elements with risky labels such as "buy" or "delete" are skipped. These are basic protections, so scan only sites you own or have permission to test.

## 📍 Status
Fallback mode has been tested on the demo site with the confused, impatient and mobile personas. The Gemini agent path has not been tested yet. Scan results are kept in memory and are lost on restart.

## 🔭 Future improvements
- Saved scan history in a database
- A final report summarising what to fix first
- More chaos tests, such as empty and invalid form submissions
- A richer dashboard
