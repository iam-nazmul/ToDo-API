# api/

Thin HTTP layer. Routes parse the request, call into `services/`, and shape
the response — nothing else.

- No DB session, no ORM model, no business logic here. If you're tempted to
  add an `if`/`for` beyond "is this `None` → 404", it belongs in `services/`.
- Every route sets `response_model=` and returns a `TodoRead` (or other
  Pydantic schema), never the ORM `Todo` instance directly.
- IDs are path params (`/todos/{id}`), never query params.
- 404 is raised here once the service returns `None`/`False` — that's the
  only error handling this layer does. Validation errors are Pydantic's job;
  don't add custom `422` handling.
- New resource? Add a router module here and `include_router` it in
  `app/main.py`.
