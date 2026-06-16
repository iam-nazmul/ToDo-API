# services/

Business logic. The only layer that decides *what* a write actually changes.

- Talks to `repositories/`, never to `AsyncSession` or the ORM query API
  directly.
- Returns ORM instances (or `None`/`bool`) — schema validation happens at
  the route, not here.
- PUT vs PATCH semantics live here: full-replace builds the update dict with
  `model_dump()`, partial-update with `model_dump(exclude_unset=True)` — see
  `TodoService.replace_todo` / `update_todo`.
- A `None`/`False` return means "not found"; routes turn that into a `404`.
  This layer never raises `HTTPException`.
