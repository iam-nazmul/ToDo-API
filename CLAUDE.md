# Todo API

Basic CRUD (Create, Read, Update, Delete) Todo API built with FastAPI.

## Architecture

```
Client (HTTP, JSON)
      │  TodoCreate / TodoUpdate          ▲  TodoRead
      ▼                                   │
app/api/todos.py          routes: parse → call service → return
      │  TodoCreate / TodoUpdate          ▲  Todo (ORM)
      ▼                                   │
app/services/todo_service.py    business logic only
      │  Todo (ORM) + dict of changes     ▲  Todo (ORM)
      ▼                                   │
app/repositories/todo_repository.py    DB queries only
      │                                   ▲
      ▼                                   │
app/db/session.py (AsyncSession)  ──  SQLite (todos.db)
```

One-way dependency chain: routes → service → repository → DB session.
Nothing skips a layer (routes never import a repository or the ORM model;
services never import `AsyncSession`).

## Tech stack

- **Python** 3.12+
- **FastAPI** — web framework / routing / OpenAPI docs
- **Pydantic v2** — request/response schemas & validation
- **Uvicorn** — ASGI server (dev: `--reload`)
- **uv** — dependency management & virtualenv (`uv add`, `uv run`, `uv sync`)
- **SQLite** via **SQLAlchemy** (async) — persistence. Swap-in only; keep the
  repository layer thin so the DB can be replaced without touching routes.
- **pytest** + **httpx.AsyncClient** — testing

## Project structure

```
app/
  main.py            # FastAPI() instance, router includes, startup/shutdown
  api/
    todos.py          # /todos routes — thin: parse → call service → return
  models/
    todo.py            # SQLAlchemy ORM model
  schemas/
    todo.py            # Pydantic schemas: TodoCreate, TodoUpdate, TodoRead
  services/
    todo_service.py    # business logic, talks to repository
  repositories/
    todo_repository.py # DB queries only, no business logic
  db/
    session.py          # engine, async session factory, get_db dependency
tests/
  test_todos.py
pyproject.toml
.env.example
```

Keep routes → service → repository as a one-way dependency chain. Routes
never touch the DB session or ORM models directly; they only see Pydantic
schemas.

## Data model

`Todo`:
| field | type | notes |
|---|---|---|
| `id` | `int` (PK, autoincrement) | |
| `title` | `str` | required, 1–200 chars |
| `description` | `str \| None` | optional |
| `completed` | `bool` | default `False` |
| `created_at` | `datetime` | server-generated, UTC |
| `updated_at` | `datetime` | server-generated, UTC, updated on every write |

## API endpoints

| Method | Path | Body | Response |
|---|---|---|---|
| `POST` | `/todos` | `TodoCreate` | `201` + `TodoRead` |
| `GET` | `/todos` | — | `200` + `list[TodoRead]` (supports `?completed=`, `?skip=`, `?limit=`) |
| `GET` | `/todos/{id}` | — | `200` + `TodoRead` or `404` |
| `PUT` | `/todos/{id}` | `TodoUpdate` (full replace) | `200` + `TodoRead` or `404` |
| `PATCH` | `/todos/{id}` | `TodoUpdate` (partial, all fields optional) | `200` + `TodoRead` or `404` |
| `DELETE` | `/todos/{id}` | — | `204` or `404` |

Errors use FastAPI's standard `HTTPException` with a `{"detail": "..."}` body.
Not-found is always `404`; validation errors are handled by FastAPI/Pydantic
and return `422` — don't write custom validation-error handling.

## Conventions

- Every function/method is fully type-hinted; no bare `dict`/`Any` in
  signatures — use the Pydantic schema or ORM model.
- Async all the way down: route handlers, service methods, repository
  methods, and the DB session are all `async def` / `AsyncSession`.
- Routes return Pydantic schemas, never ORM model instances directly
  (set `response_model=` on every route).
- IDs are path parameters, never query params.
- No business logic in `api/`; no DB calls in `services/`; no business logic
  in `repositories/`.
- Settings (DB URL, etc.) come from environment variables via a Pydantic
  `BaseSettings` class, not hardcoded.
- Code comments are minimal — explain *why*, not *what*; don't restate what
  the next line already says. Skip comments on self-evident code.
- When a method overrides/extends behavior from a parent class
  (`DeclarativeBase`, `BaseModel`, etc.), reference the parent method in the
  docstring instead of re-explaining its behavior.
- Each `app/<module>/` package has its own `README.md` for developers/agents
  working in that module; the root `README.md` is for users of the running
  API, not contributors.

## Commands

```bash
uv sync                                   # install dependencies
uv run uvicorn app.main:app --reload      # run dev server (http://127.0.0.1:8000)
uv run pytest                             # run tests
uv run pytest -k test_create_todo -v      # run a single test
```

Interactive API docs are auto-served at `/docs` (Swagger UI) and `/redoc`.

Port 8000 may already be taken by another local service (e.g. a Frappe
bench on this machine runs there) — pass `--port` to use a different one:
`uv run uvicorn app.main:app --reload --port 8001`.

## Testing

- One test module per resource (`tests/test_todos.py`).
- Use `httpx.AsyncClient` against the FastAPI app via `ASGITransport` — no
  real network calls.
- Each test gets a fresh in-memory SQLite DB (override the `get_db`
  dependency); tests must not depend on execution order or shared state.
- Cover: create → 201 with correct body; get missing id → 404; update →
  fields actually change; delete → subsequent get is 404.
