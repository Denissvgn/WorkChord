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

Tests that need the mapped schema ask for `postgres_schema_database`: a fresh
database copied (`CREATE DATABASE ... TEMPLATE`) from one template per test
process that already holds `Base.metadata.create_all`. A copy takes a fraction
of the time `create_all` takes. Use `postgres_database` for an empty database,
for example to run migrations.

## Before a pull request

Run the test files your change can reach first, then the whole suite in
parallel when you need it. Commands run from `backend/`; `<uv>` stands for the
`uv run` prefix in `AGENTS.md` (`PYTHONPATH=.. UV_PROJECT_ENVIRONMENT=<scratch>/backend-venv
../.venv/bin/uv run --frozen --all-extras --all-groups`).

The selector reads your committed changes against `main` and prints JSON.
`"mode": "full"` means a shared file (a conftest, a test helper, a model, a
migration, a lock file and so on) changed and the whole suite applies:

```bash
../.venv/bin/python ../scripts/ci/select_backend_tests.py \
  --base "$(git merge-base origin/main HEAD)" --head HEAD > /tmp/backend-selection.json
../.venv/bin/python -c 'import json; d = json.load(open("/tmp/backend-selection.json")); print(" ".join(t.removeprefix("backend/") for t in d["tests"]) if d["mode"] == "selected" else "tests")' > /tmp/backend-tests.txt
<uv> python -m pytest -n 4 $(cat /tmp/backend-tests.txt)
```

`-n 4` runs four pytest-xdist workers; leave it out to run serially. Each
worker is a separate process with its own temporary directory, SQLite files,
settings cache and PostgreSQL schema template, so a parallel run needs no
extra setup, with or without `POSTGRES_ADMIN_URL`. On a shared machine keep the
worker count at or below the free cores. CI keeps its serial file shards, and
`tests/support/database_shards.py` refuses `-n`.

Run one test on both dialects with the shared fixture. Import it once in the
test module and decorate each test; `db_session` and every fixture built on
`db_session_factory` then follow the selected database:

```python
from tests.support.both_databases import both_databases, both_databases_session_factory  # noqa: F401

@both_databases
async def test_roster(db_session): ...
```

The SQLite variant is marked `sqlite`. The PostgreSQL variant is marked
`postgresql` and `allow_network`, runs on a `postgres_schema_database` copy and
skips when `POSTGRES_ADMIN_URL` is not set. Undecorated tests in the module stay on SQLite.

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
credential handling keep sending real credentials. A route that authenticates
an agent key in a dependency needs a real key: `mint_agent_key(db, actor_id)`
stores one for an existing actor and `as_authority(..., agent_key=key)` sends
it. The module docstring lists exactly what is bypassed and what still runs.

Psycopg is a packaged runtime dependency. CI pins PostgreSQL 18.4 by digest,
runs both dialect lanes, and validates the installed wheel outside the source
tree, including the `workchord-mcp`, `workchord-worker`,
`workchord-db-migrate`, `workchord-db-cutover`, and
`workchord-db-closeout` entry points plus their packaged evidence schemas.
