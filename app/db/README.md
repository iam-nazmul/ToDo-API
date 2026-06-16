# db/

Engine, session factory, and the `get_db` FastAPI dependency.

- `Base` (the declarative base all models subclass) lives here, not in
  `models/`, so `models/` only needs to import it.
- `engine`/`async_session_factory` are created once at import time from
  `app.config.get_settings()` — don't construct a second engine elsewhere.
- `get_db` yields one `AsyncSession` per request; tests override this
  dependency (see `tests/conftest.py`) rather than swapping the engine.
