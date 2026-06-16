# Todo API

A small CRUD API for managing todos, built with FastAPI.

## Quickstart

```bash
uv sync
uv run uvicorn app.main:app --reload --port 8001
```

Open http://127.0.0.1:8001/docs for interactive API docs (Swagger UI), or
http://127.0.0.1:8001/redoc for ReDoc.

## Endpoints

| Method | Path | Description |
|---|---|---|
| `POST` | `/todos` | Create a todo |
| `GET` | `/todos` | List todos (optional `?completed=`, `?skip=`, `?limit=`) |
| `GET` | `/todos/{id}` | Get a single todo |
| `PUT` | `/todos/{id}` | Replace a todo |
| `PATCH` | `/todos/{id}` | Update part of a todo |
| `DELETE` | `/todos/{id}` | Delete a todo |

## Example

```bash
curl -X POST http://127.0.0.1:8001/todos \
  -H "Content-Type: application/json" \
  -d '{"title": "Buy milk"}'
```

## Configuration

Copy `.env.example` to `.env` and set `DATABASE_URL` if you don't want the
default local SQLite file.

## Running tests

```bash
uv run pytest
```

---

Looking to work on the codebase itself? See [CLAUDE.md](CLAUDE.md) for
architecture and conventions, and the `README.md` in each `app/` subpackage
for module-specific notes.
