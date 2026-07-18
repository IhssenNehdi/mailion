# Mailion

Mailion is an AI-powered email monitoring prototype. The current version focuses on job-related Gmail messages: it fetches recent emails, classifies them with an AI model, stores structured results in SQLite, and exposes a dashboard plus chat agent through a FastAPI backend and React frontend.

## Current Scope

Current flow:

```text
Gmail -> email fetcher -> AI classifier -> SQLite -> FastAPI -> React dashboard/chat
```

Current categories:

- `job_interview`
- `rejection`
- `status_update`
- `other`

This is not yet the final general Mailion assistant. See [dev_Plan.md](dev_Plan.md) for the stabilization plan and long-term roadmap.

## Project Structure

```text
.
├── ai_layer/          # LangChain/LangGraph agents and prompts
├── db/                # SQLite connection, schema, reads, and writes
├── frontend/          # React + Vite dashboard
├── routers/           # FastAPI route modules
├── fetch_emails.py    # Gmail message fetch and parsing helpers
├── google_api.py      # Google OAuth/service creation helper
├── main.py            # Standalone polling loop
├── run.py             # Gmail service bootstrap/demo code
├── server.py          # FastAPI app entry point
└── dev_Plan.md        # Development and product roadmap
```

## Requirements

Backend:

- Python 3.10+
- Gmail API credentials
- OpenAI API key

Frontend:

- Node.js
- npm

## Environment

Create a local `.env` file in the project root.

```env
OPENAI_API_KEY=your_openai_api_key
LANGSMITH_API_KEY=optional_langsmith_key
LANGSMITH_TRACING=true
LANGSMITH_PROJECT=emails_job_classifier
```

Recommended future variables:

```env
CLASSIFIER_MODEL=gpt-5.4-nano
AGENT_MODEL=gpt-5.4-mini
```

Do not commit `.env`.

## Gmail Credentials

The app currently expects a Gmail OAuth client file at:

```text
credentials.json
```

The app stores local OAuth tokens under:

```text
token files/
```

These files are ignored by git and should stay local.

Current warning: backend startup can fail if the saved Gmail token is expired or revoked. If Gmail auth breaks, remove the saved token file and run the OAuth flow again.

## Backend Setup

Install Python dependencies:

```powershell
python -m venv .venv
.\.venv\Scripts\Activate.ps1
pip install -r requirements.txt
```

Initialize the database:

```powershell
python -m db.init_db
```

Run the FastAPI backend:

```powershell
uvicorn server:app --reload --host 127.0.0.1 --port 8000
```

API root:

```text
http://127.0.0.1:8000
```

## Frontend Setup

Install dependencies:

```powershell
cd frontend
npm install
```

Run the dev server:

```powershell
npm run dev
```

Frontend default URL:

```text
http://127.0.0.1:5173
```

## Main API Routes

```text
POST /api/poll/
POST /api/auto_poll/start
POST /api/auto_poll/stop
GET  /api/auto_poll/status
GET  /api/data/emails
GET  /api/data/interviews
GET  /api/data/rejections
GET  /api/data/status-updates
POST /api/agent/chat
```

## Current Known Issues

- Gmail service is created at import time through `run.py`.
- `run.py` calls Gmail and prints results at import time.
- Backend startup fails when the saved Gmail token cannot refresh.
- OpenAI model names are hardcoded in `ai_layer/ai_models_manager.py`.
- AI JSON parsing is fragile and should use schema validation.
- Chat agent tools only expose email and interview reads, not all available DB readers.
- `thread_id` is fetched from Gmail but not stored in the DB.
- Frontend text says unread mail, but the poll payload currently sends `unread: false`.
- Frontend lint currently fails because of broad `any` usage and one hook lint warning.
- There is no real automated test suite yet.

## Useful Commands

Compile-check project Python files:

```powershell
Get-ChildItem -Path . -Recurse -Filter *.py |
  Where-Object { $_.FullName -notmatch '\\.venv\\|__pycache__|\\.understand-anything\\' } |
  ForEach-Object { python -m py_compile $_.FullName }
```

Build frontend:

```powershell
cd frontend
npm run build
```

Lint frontend:

```powershell
cd frontend
npm run lint
```

Inspect git status including ignored files:

```powershell
git status --short --ignored
```

## Next Development Step

Before adding new Mailion features, stabilize the prototype:

1. Move Gmail service creation behind a lazy function.
2. Make backend startup independent from Gmail token health.
3. Add Gmail status/reconnect behavior.
4. Make AI model names configurable.
5. Add `.env.example`.
6. Add basic backend tests.
7. Fix frontend lint.
8. Commit a clean baseline.
