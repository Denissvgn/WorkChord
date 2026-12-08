# Backend test harness

Fast tests use an isolated temporary SQLite database and block unapproved
network access:

```bash
PYTHONDONTWRITEBYTECODE=1 PYTHONPATH=backend \
  .venv/bin/python -m pytest -q -m "not postgresql" backend/tests
```

PostgreSQL integration tests require a local PostgreSQL 18 server and create a
fresh `workchord_test_<uuid>` database for every test. The lifecycle refuses
non-test environments, non-local hosts, or a database without that exact name
shape. Every owned database is force-dropped in fixture cleanup.

```bash
DEPLOYMENT_ENVIRONMENT=test \
POSTGRES_ADMIN_URL=postgresql+psycopg://postgres:postgres@127.0.0.1:5432/postgres \
PYTHONDONTWRITEBYTECODE=1 PYTHONPATH=backend \
  .venv/bin/python -m pytest -q -m postgresql backend/tests
```

Run one test on both dialects with the shared fixture. Import it once in the
test module and decorate each test; `db_session` and every fixture built on
`db_session_factory` then follow the selected database:

```python
from tests.support.both_databases import both_databases, both_databases_session_factory  # noqa: F401

@both_databases
async def test_roster(db_session): ...
```

The SQLite variant is marked `sqlite`. The PostgreSQL variant is marked
`postgresql` and `allow_network`, builds the schema with
`Base.metadata.create_all` in a fresh database and skips when
`POSTGRES_ADMIN_URL` is not set. Undecorated tests in the module stay on SQLite.

Send an HTTP request as a given authority with `tests/support/authority.py`
instead of patching the identity resolver by hand. The fixture installs a
resolver keyed by the `X-Test-Authority` header; each `as_authority` wrapper
sends its requests as a real `Authority`, so one client can switch authority per
call and every authorization check after identity resolution runs unchanged:

```python
from tests.support.authority import as_authority, http_authority_override  # noqa: F401

@pytest.mark.usefixtures("http_authority_override")
async def test_viewer_cannot_edit(client):
    viewer = as_authority(client, "human", project_roles={project_id: "viewer"})
    assert (await viewer.patch(f"/api/tasks/{task_id}", json=change)).status_code == 403
```

The helper bypasses credential parsing: keys, cookies and bearer tokens are not
read, and the roles are the ones passed, not the memberships in the database.
Requests without the header still reach the real resolver, so tests of
credential handling keep sending real credentials. The module docstring lists
exactly what is bypassed and what still runs.

Psycopg is a packaged runtime dependency. CI pins PostgreSQL 18.4 by digest,
runs both dialect lanes, and validates the installed wheel outside the source
tree, including the `workchord-mcp`, `workchord-worker`,
`workchord-db-migrate`, `workchord-db-cutover`, and
`workchord-db-closeout` entry points plus their packaged evidence schemas.
