# Mailion Development Plan

## Current App Summary

The current project is a job-email monitoring prototype.

```text
Gmail -> fetch recent emails -> AI classification -> SQLite -> FastAPI -> React dashboard/chat
```

It has real functionality and an existing local database, but it is not ready to use as-is because backend startup currently depends on a valid Gmail OAuth token.

## Current Status

Working:

- FastAPI backend with poll, auto-poll, data, and chat routes.
- React dashboard.
- Frontend production build passes.
- Python source files compile.
- SQLite database contains previously ingested mail data.

Blocked or unfinished:

- Backend startup fails when the saved Gmail token is invalid.
- Gmail service and Gmail API calls happen at import time.
- OpenAI model names are hardcoded.
- Frontend lint fails.
- No real automated test suite.
- Git repository has no commits and most files are untracked.

## Fix Current App First

### 1. Fix Gmail Auth

Current issue:

- The saved OAuth token can expire or become invalid.
- When refresh fails, the backend crashes during startup.

Needed:

- Add reconnect/reset-token flow.
- Handle expired or revoked tokens gracefully.
- Let the backend start even if Gmail is disconnected.
- Add a status endpoint such as `/api/gmail/status`.
- Document how to regenerate the Gmail token.

### 2. Remove Import-Time Side Effects

Current issue:

- `run.py` creates the Gmail service immediately when imported.
- `run.py` also calls Gmail and prints message results at import time.
- Because routers import `service`, the whole API startup depends on Gmail working.

Needed:

- Replace global `service` with a lazy `get_gmail_service()` function.
- Move demo Gmail calls under `if __name__ == "__main__":`.
- Only connect to Gmail when a poll action actually needs it.

### 3. Make AI Model Names Configurable

Current issue:

- Models are hardcoded in the AI layer.

Needed `.env` variables:

```env
CLASSIFIER_MODEL=gpt-5.4-nano
AGENT_MODEL=gpt-5.4-mini
```

Also add clear startup errors if config is missing or invalid.

### 4. Clean Secrets and Local Data

Keep these ignored:

- `.env`
- `credentials.json`
- `token files/`
- `data/`
- `.venv/`
- `__pycache__/`

Needed:

- Add `.env.example`.
- Document Gmail credential setup.
- Document OAuth token reset.
- Rotate API keys if this folder was ever shared.

### 5. Add Project Docs

Add a root `README.md` with:

- Project purpose.
- Backend setup.
- Frontend setup.
- Environment variables.
- Gmail OAuth setup.
- Database location.
- Manual poll usage.
- Auto-poll usage.
- Troubleshooting.

### 6. Commit a Clean Baseline

Needed:

- Verify secrets and local data are ignored.
- Commit source, config, frontend, backend, and docs.
- Do not commit `.env`, Gmail credentials, token files, local DB, virtualenv, or generated caches.

## Code Quality and Inefficiencies

### Polling

Current:

- Polls Gmail repeatedly with query strings such as `is:unread newer_than:7d`.
- Uses `email_exists()` to skip duplicates.

Problems:

- Re-scans overlapping email windows.
- Does not use Gmail incremental history.

Later improvement:

- Store Gmail `historyId`.
- Sync incrementally.
- Track last successful sync.
- Separate fetching from classification.

### Auto-Polling

Current:

- Uses an in-memory `asyncio.Task`.

Problems:

- State disappears on backend restart.
- No persistent schedule.
- Long AI work runs inside the API process.

Later improvement:

- Use APScheduler, Celery, RQ, or another worker.
- Store auto-poll config in the database.
- Keep poll-run logs.

### Database Schema

Current job-specific tables:

- `emails`
- `job_interviews`
- `rejections`
- `status_updates`

This is fine for the prototype but too narrow for general Mailion.

Future general schema:

- `accounts`
- `threads`
- `messages`
- `message_labels`
- `ai_classifications`
- `ai_summaries`
- `extracted_entities`
- `tasks`
- `actions`

### AI Output Parsing

Current:

- The model is prompted to return JSON.
- The app parses text with `json.loads()`.

Problems:

- Malformed JSON breaks processing.
- No schema validation.
- Confidence is loosely specified.

Later improvement:

- Use structured outputs.
- Validate with Pydantic.
- Store parse failures.
- Add retry or repair logic.

### Tests

Current:

- No real test suite.
- `test.py` is only a manual OpenAI check.

Needed tests:

- Gmail query builder.
- Email body parsing.
- DB reads/writes.
- AI output parsing.
- API routes with mocked Gmail and AI.
- Frontend type/lint checks.

### Frontend

Current:

- Production build passes.
- Lint fails due to broad `any` usage and one React hook warning.

Needed:

- Add API response types.
- Replace `any` in dashboard state.
- Fix hook lint warning.
- Move API base URL to env/config.

## Minimal Stabilization Plan

Goal: make the current job-email app reliable enough to run again.

```text
Phase 0: Stabilize current prototype
  1. Fix Gmail OAuth/token refresh behavior.
  2. Remove Gmail API work from import time.
  3. Make backend start even if Gmail is disconnected.
  4. Add Gmail status endpoint.
  5. Make OpenAI model names configurable.
  6. Add README and .env.example.
  7. Add basic backend tests.
  8. Fix frontend lint.
  9. Commit clean baseline.
```

Target result:

- Backend starts reliably.
- Frontend starts reliably.
- Manual Gmail polling works after OAuth is connected.
- Stored data can be viewed.
- Chat agent can answer from stored emails.
- New development starts from a clean git baseline.

## First General Mailion Prototype

Goal: evolve from a job-email monitor into a general AI-powered email assistant.

```text
Gmail account
  -> sync recent emails
  -> store messages and threads
  -> AI classifies general category
  -> AI extracts useful entities and tasks
  -> dashboard shows inbox intelligence
  -> chat agent answers from stored mail
```

Initial categories:

- `job`
- `finance`
- `travel`
- `shopping`
- `security`
- `personal`
- `newsletter`
- `support`
- `calendar_event`
- `task_action_needed`
- `other`

Minimal V1 features:

- Connect or reconnect Gmail.
- Sync latest N emails.
- Store message metadata, body preview, and thread ID.
- Classify each email into general categories.
- Generate short email summaries.
- Detect whether action is needed.
- Show an inbox-style dashboard.
- Filter by category, sender, date, and action-needed status.
- Chat over stored emails.

## End Mailion Direction

Mailion should become an AI command center for email.

Long-term abilities:

- Understand inbox state.
- Find old emails through natural language.
- Summarize long threads.
- Detect tasks and follow-ups.
- Draft replies.
- Track commitments.
- Group related emails.
- Alert on important messages.
- Let the user ask: "What needs my attention?"

## Roadmap

```text
V0: Fix current job-mail app.
V1: General email ingestion and generic categories.
V2: Thread summaries and semantic search/chat.
V3: Action queue: reply, follow up, snooze, mark done.
V4: Multi-account support.
V5: Drafting and safe email actions.
V6: Full Mailion assistant with rules, automations, memory, and inbox workflows.
```

## Immediate Next Move

Do not add new features first.

The next best step is to stabilize the current app:

1. Fix Gmail auth.
2. Remove import-time Gmail side effects.
3. Make backend start cleanly.
4. Add basic docs and tests.
5. Commit the clean baseline.
