# models/

SQLAlchemy ORM models only — table shape, column types, constraints.

- One file per resource (`todo.py` → `Todo`). All models subclass `Base`
  from `app/db/session.py`.
- No business logic, no validation beyond what the DB schema itself
  enforces (`nullable=False`, `String(200)`, etc.) — that's the job of
  `schemas/` (request-time) and `services/` (business rules).
- `created_at`/`updated_at` are server-generated (`server_default=func.now()`,
  `onupdate=func.now()`) — never set them from application code.
- `api/` and `schemas/` must never import from here; only `repositories/`
  and `services/` touch ORM instances.
