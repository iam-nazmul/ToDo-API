---
name: run
description: Launch and drive the Todo API (FastAPI + uv + SQLite) — install deps, start the dev server, hit endpoints, and run the test suite. Use when asked to run, start, or verify this app works.
---

# Running the Todo API

This is a FastAPI Todo CRUD app managed with `uv`. See [CLAUDE.md](../../../CLAUDE.md)
for the full tech stack, project structure, and conventions.

## Setup

```bash
uv sync   # installs dependencies into .venv from pyproject.toml
```

Copy `.env.example` to `.env` first if it exists and isn't already present —
settings (DB URL, etc.) are read from environment variables via a Pydantic
`BaseSettings` class.

## Start the dev server

```bash
uv run uvicorn app.main:app --reload --port 8001
```

- Port 8000 is often already taken on this machine (e.g. a Frappe bench
  listens there) — default to `8001` unless told otherwise, and check
  `ss -ltnp | grep :PORT` before assuming a bind failure means a crash.
- Serves at `http://127.0.0.1:8001`
- Interactive docs at `http://127.0.0.1:8001/docs` (Swagger) and `/redoc`
- Run this with `run_in_background: true` (Bash tool) so it doesn't block —
  the server stays up until killed. Check the background output for the
  "Application startup complete" line before treating it as ready, and watch
  for reload errors after edits.

## Exercise the API manually

Once the server is up, use `curl` against `/todos`:

```bash
# create
curl -s -X POST http://127.0.0.1:8001/todos \
  -H "Content-Type: application/json" \
  -d '{"title": "Buy milk"}'

# list (supports ?completed=&skip=&limit=)
curl -s http://127.0.0.1:8001/todos

# get one
curl -s http://127.0.0.1:8001/todos/1

# partial update
curl -s -X PATCH http://127.0.0.1:8001/todos/1 \
  -H "Content-Type: application/json" \
  -d '{"completed": true}'

# delete
curl -s -X DELETE http://127.0.0.1:8001/todos/1 -o /dev/null -w '%{http_code}\n'
```

Expect `201` on create, `404` + `{"detail": "..."}` for missing ids, `422`
for validation errors (don't treat `422` as a bug — that's Pydantic doing
its job).

## Run the test suite

```bash
uv run pytest                             # full suite
uv run pytest -k test_create_todo -v      # a single test, verbose
```

Tests use `httpx.AsyncClient` over `ASGITransport` (no real network calls)
against a fresh in-memory SQLite DB per test via a `get_db` dependency
override — so don't expect server logs from a running instance to show test
traffic, and don't run the dev server and tests against the same DB file.

## Verifying a change works end-to-end

1. `uv sync` (only if dependencies changed)
2. Start the dev server in the background, confirm startup log
3. Run the relevant `curl` calls above to exercise the changed endpoint
4. Run `uv run pytest` and confirm it passes
5. Stop the background server when done
