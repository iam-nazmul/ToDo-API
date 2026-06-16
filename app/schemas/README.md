# schemas/

Pydantic v2 request/response models — the only shape `api/` is allowed to
see or return.

- One file per resource, three schemas: `<X>Create` (POST body), `<X>Update`
  (PUT/PATCH body, all fields `Optional`), `<X>Read` (response, with
  `model_config = ConfigDict(from_attributes=True)` so it builds straight
  from an ORM instance).
- Field constraints (`min_length`, `max_length`, etc.) live here, not in the
  model or a route — let Pydantic produce the `422`.
- `Update` schemas are shared between PUT and PATCH; the difference between
  "full replace" and "partial" is handled in `services/`, not by adding a
  second schema.
