Alembic migrations (async SQLAlchemy 2, psycopg 3). Always run as the **owner** role
(`MIGRATIONS_DATABASE_URL`); the app role cannot change the schema.

```bash
make migrate                          # upgrade dev DB to head
make migrate-down                     # roll back one step
make migration m="add capa tasks"     # autogenerate from models, then REVIEW the file
```

Rules
- `env.py` imports every `app/modules/*/models.py`; no hand-kept model list.
- Autogenerate drafts; a human reviews. Add by hand what it can't see: RLS policies, grants,
  triggers, partitions, views (SQL sources live in `../../database/`).
- Every migration has a working `downgrade()`. The integration suite runs base -> head -> base -> head
  on `ruveqalabs_test` and `alembic check` must report no drift.
- Revision IDs are sequential and readable: `0001`, `0002`, … (`--rev-id`).
