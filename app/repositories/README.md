# repositories/

DB queries only — no business logic, no schema knowledge.

- Every method takes/returns ORM instances (or primitives like `bool`),
  never Pydantic schemas.
- Owns `commit()`/`refresh()` — callers (`services/`) don't touch the
  session directly.
- Filtering/pagination (`completed`, `skip`, `limit` on `list()`) lives here
  as plain SQLAlchemy `select()` construction; don't push it up into
  `services/`.
