# Backend test harness

Fast tests use an isolated temporary SQLite database and block unapproved
network access.

PostgreSQL integration tests require a local PostgreSQL 18 server and create a
fresh `workchord_test_<uuid>` database for every test. The lifecycle refuses
non-test environments, non-local hosts, or a database without that exact name
shape. Every owned database is force-dropped in fixture cleanup.

Tests that need the mapped schema ask for `postgres_schema_database`: a fresh
database copied (`CREATE DATABASE ... TEMPLATE`) from one template per test
process that already holds `Base.metadata.create_all`. A copy takes a fraction
of the time `create_all` takes. Use `postgres_database` for an empty database,
for example to run migrations.

`sqlite_engine`, and every fixture built on it, works the same way: each test
gets its own copy of one SQLite file per test process that already holds the
mapped schema.

Tests that drive the iteration CLI as a separate process start it with
`tests/support/preloaded_cli.py`. `PreloadedCli` forks each process from a
server that has already imported the CLI, which saves over a second per call;
`InterpreterCli` starts a fresh interpreter.

## The working day

A test gives the same result on every day. Every test runs with the server's
working day fixed to `DEFAULT_WORKING_DAY` in `tests/support/working_day.py`,
without asking for it. Schedule runs, the recalculation that follows started or
submitted work and the incremental scheduler plan from that day, and a default
calendar is created for its year. For another fixed day, call
`pin_working_day(monkeypatch, day)` or set your own fixed clock, with a day and
work that the test's calendar covers. Only a test marked `real_working_day` gets
the real day; say why beside the marker. Leases, expiry, sessions and checks
that pass their own instant keep the real clock. A lease or expiry test may move
a service clock from the real time by under a day in all, written in numbers
(`timedelta(hours=7)`).
The work service's clock must then read the real time anew on each call, such as
`lambda: utc_now() + timedelta(hours=7)`, and its work still lands on the working
day. The iteration coordinator reads a clock of its own, so a test
that lets it work on seeded data is marked `real_working_day`, and its dates hold
the real day; `routed_task_workspace` refuses a test without the marker.

Three checks catch a test that depends on the date.

- A test whose schedule run still reads the real clock, because it undid the
  fixed day or put the real clock back, fails.
- A test fails when the iteration coordinator or the dispatch command takes up a
  task that the application served by the real time: set
  `agent_work_service.utc_now` to a fixed time for the command, and mark a
  coordinator test.
- `tests/test_working_day_guard.py` reads the test sources and refuses a calendar
  day or year made from the real clock. Do not write today's date into test data
  and do not compare with it while the test runs. Where the real day is meant,
  say why on the line or directly above it: `# real clock: <reason>`. A reason
  above a function does not cover the lines inside it.

The source check covers these ways and no others:

- `date.today()` and `datetime.today()`, called or passed on
- `.date()`, `.year`, `.month`, `.day` or a date-only format of the time
- `date.fromtimestamp()` and `date.fromordinal()` of the time
- the time kept in a local or module name, or returned by a helper or fixture of
  the same file
- a loop, comprehension or `with` target that takes the time
- `timetuple()`
- `datetime.date(x)` and the other day methods called on the class
- a day cut or split out of a time text, ISO or mixed format
- the database's current date, by `func` or in SQL text
- days counted from a fixed date
- a working-day or service clock set from the real clock, other than a lease
  shift
- a real time read once and handed over as `clock=` by a lambda or a function of
  the same file
- `working_today()` where it runs before the day is fixed

The checks do not see the following, so write dates that stay true in these
cases:

- the iteration coordinator's own clock where it stops before it picks a task,
  and the server time that work and queue reads send;
- the dates of a test that is marked `real_working_day`: they have to hold every
  day;
- the product's other reads of the real date, such as the days overdue in a
  notice, the date of a recorded approval, a project's forecast and the
  reactivation date check;
- a program that a test starts with a clock of its own, such as a command-line
  client;
- the clock of a PostgreSQL server;
- a day taken from a time that the product or the database stored, or that a
  response or a file carries;
- a real time that becomes a day only after it passed through a parameter of a
  function or lambda that no fixture fills, an object or class attribute or
  method, a name set with `global`, a function returned by a function, a `match`
  pattern or a regular expression;
- a day reached otherwise than by a usual call: a name given as text (`getattr`,
  `methodcaller`), a method passed on (`map(datetime.date, moments)`),
  `__format__`, `today()` called on a value, or a time tuple read by position;
- `ctime()` or an HTTP date of the real time, and SQL text kept in a name or
  built from parts;
- a day cut out of a time text at a computed position or one counted from the
  end;
- days counted from a date that the file does not write out, or with a divisor
  kept in a name;
- a text of the real time that went through `dict(...)`, the form of a scripted
  server's payload;
- a clock set on a mock after it was made, or set under another name;
- a real time read once and handed over as a clock in another way, such as by
  position, under another argument name or through `partial`;
- `working_today()` in a helper that runs before the day is fixed;
- a helper or fixture of another file, `conftest.py` included, that reads the
  real clock.

## Before you push

This is the list for a push or a pull request. Run it from the checkout root.
The commands work in zsh and bash as written.

1. Commit, then run `git fetch origin`. The selection reads committed changes only.
2. Start a disposable PostgreSQL of your own. If Docker says that the name is
   taken, that container is not yours: leave it alone and use another name in
   every command here.

   ```bash
   docker run -d --rm --name workchord-checks-pg -e POSTGRES_PASSWORD=pw -p 127.0.0.1::5432 postgres:18.4-bookworm &&
     until docker exec workchord-checks-pg pg_isready -q -h 127.0.0.1 -U postgres; do sleep 1; done
   ```

3. Run the backend tests that your change selects and the CI helper tests. The
   `&&` keeps a failure of the first in the exit status.

   ```bash
   DEPLOYMENT_ENVIRONMENT=test POSTGRES_ADMIN_URL="postgresql+psycopg://postgres:pw@$(docker port workchord-checks-pg 5432)/postgres" scripts/ci/run_backend_checks.sh selected -- -n 4 &&
     scripts/ci/run_backend_checks.sh helpers
   ```

   Then stop your container, after a failure too:

   ```bash
   docker stop workchord-checks-pg
   ```

4. Run the frontend checks when you changed `frontend/`, a file listed in
   `scripts/ci/shared_frontend_files.json`, or a refusal code. Run all of them.
   `npx vitest run` alone leaves out the navigation and script tests.

   ```bash
   npm --prefix frontend ci &&
     npm --prefix frontend run build &&
     npm --prefix frontend run lint &&
     WORKCHORD_TEST_WORKERS=4 NODE_OPTIONS="--no-experimental-webstorage" npm --prefix frontend run test:run
   ```

5. Check what a passing run can miss:
   - **A file that frontend tests read from outside `frontend/`** goes into
     `scripts/ci/shared_frontend_files.json`
     ([details](../../docs/local-development.md#share-a-file-with-the-frontend-tests)).
     The frontend tests pass on your machine without it. `helpers` fails for a
     path made with `resolve` or `join` from `process.cwd()` or `__dirname`, or
     with `new URL(..., import.meta.url)`. It does not see other forms, such as
     `readFileSync('../config/x.json')` or an import of a file from outside:
     check those yourself.
   - **A new refusal code** for a review, a verification or a Team page request.
     The backend tests fail until it is where it belongs, and their failures say
     where:
     - review and verification: a next step in
       `backend/app/refusal_next_steps.py`, or a reason in `NO_NEXT_STEP` in
       `test_refusal_next_steps.py`; a code that the task page shows also goes
       into `config/refusal-next-step-kinds.json`;
     - Team page requests: an entry in `config/agent-team-refusal-codes.json`,
       or a reason in `test_agent_team_refusal_codes.py`.

     Each new entry in those two `config/` files needs an English and a Russian
     sentence in `frontend/src/i18n/`, and only the frontend tests check the
     sentences. A refusal of another kind needs none of this: when these tests
     pass, add nothing. An entry in `NO_NEXT_STEP` for a code that they do not
     collect fails as a stale one.
   - **Tests away from the file you edited** may name what you changed. Search for
     the old name or text:
     `git grep -n 'old name or text' -- backend/tests frontend/src scripts/ci/tests`
   - **A central module** (authority, commands, models, migrations, `conftest.py`,
     or a module that most tests import) selects the whole suite. Let it run: a
     list you pick yourself or the early signal does not replace it.
   - **A failure that depends on order:** run the file alone and report both
     results. A migration run leaves logging as it was, so a test does not
     re-enable loggers.
   - **Migrations, API response schemas, MCP tools and role packages** have their
     own steps in [AGENTS.md](../../AGENTS.md).
6. Report what ran: the commit after `Candidate HEAD` (`clean`, and the one you
   push), the `Backend selection` line, `pytest results` and the PostgreSQL lines
   under it, the helper counts and the frontend totals. `No backend tests ran`,
   `PostgreSQL NOT covered` and `Marked postgresql, but opened no PostgreSQL
   database` are gaps to name, not passes. Do not pipe a check into
   `tail` or `grep`, which replaces its exit status.

## The local wrapper

`run_backend_checks.sh` uses Python and uv from the primary checkout's `.venv`
and installs the candidate in a temporary backend environment using its frozen
lockfile and all extras and groups. Linked worktrees use it too.

```bash
scripts/ci/run_backend_checks.sh selected -- -n 4
scripts/ci/run_backend_checks.sh pytest tests/test_runtime_boundaries.py -- -n 4
scripts/ci/run_backend_checks.sh pytest tests -- -n 4
scripts/ci/run_backend_checks.sh helpers
```

`selected` compares with `origin/main`; use `selected --base REF` for another
ref. The wrapper reports the selector's decision and runs the whole suite when
the selector calls for it. An empty selection exits with an error. A run in which
every test was skipped or only listed exits with 0 and says that no test ran.
`PostgreSQL tests: N ran` counts the tests during which a connection to a
PostgreSQL database was opened, whether they passed or failed. A marker or a
configured address alone does not count, and neither does a connection that only
a child process opens.
Tests get `backend/` as their only import path, as in CI: a test file that
imports from the repository root (`scripts`) puts it on `sys.path` itself.
Explicit pytest paths are relative to `backend/`. Quote each path containing
spaces and pass pytest options after `--`. The `helpers` command also requires
Node.js on `PATH`.

`-n 4` runs four pytest-xdist workers; leave it out to run serially. Each
worker is a separate process with its own temporary directory, SQLite files,
settings cache and PostgreSQL schema template, so a parallel run needs no
extra setup, with or without `POSTGRES_ADMIN_URL`. On a shared machine keep the
worker count at or below the free cores. CI splits each database lane into two
file shards and runs each shard with several workers (`SHARD_WORKERS` in
`scripts/ci/run_disposable_checks.py`); `tests/support/database_shards.py`
checks that the workers together ran every planned test exactly once. Mark a
test that measures a live server `runs_alone` to keep other workers idle while
it runs; the marker has no effect outside a parallel CI shard. Each
lane's job summary lists its slowest files, and the job shows a warning when the
lane uses 60% of its time limit (`scripts/ci/lane_report.py`).

## Shared helpers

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

## What a change selects

The selector serves `run_backend_checks.sh selected` only. The database shards
in CI run the whole suite for every code change.

Measured on 2026-12-25 at commit `c4c08bba47`: 315 test files and 9163 tests,
6582 on the SQLite path and 2581 on the PostgreSQL path.

| Changed file | Selection | Tests (SQLite + PostgreSQL) |
| --- | --- | --- |
| `app/http_authority.py` | full, by the shared-file rule | 9163 (6582 + 2581) |
| `app/project_access.py` | full, the import graph reaches every test file | 9163 (6582 + 2581) |
| `app/cli/iteration_throttle.py` | 39 files | 3074 (2656 + 418) |
| `app/cli/agent_preflight.py` | 14 files, the always-run set | 340 (276 + 64) |

The authority layer is not a leaf. The shared `conftest.py` imports
`app.database`, which reaches `app/http_authority.py` through `app.commands` and
`app.authority` by imports inside functions, so every test file depends on it in
the static graph. Counting only imports at module level, 224 of the 315 files
still do. Of 449 modules under `app/`, 134 select the full suite by rule, 275
more because the graph reaches every test file, and 40 select 14 to 40 files.
Removing the two authority files from the shared list would change nothing.

A narrower selection for shared inputs needs all of this first, and the owner's
approval:

1. A record from running the whole suite on both databases of which authority
   code each test file executes, including through the route dependency, MCP,
   the CLIs and subprocesses. The import graph cannot supply it.
2. A stated set of past changes and planted defects for which the narrower
   selection finds every failure the whole suite finds, order-dependent ones
   included.
3. A period in which both selections are computed and every miss is recorded.

## The early signal

`scripts/ci/run_early_signal.py` runs a fixed set of existing tests at the end of
the "Packaging and contracts" job: agent, admin and project permissions, MCP
write scopes, and logging across an in-process migration, on both databases. It
adds to the suite and replaces no part of it. A test that moves or is renamed
must be updated in `EARLY_SIGNAL`; the CI helper suite fails otherwise. A run
also fails when fewer cases run on a database path than `MINIMUM_CASES` states;
the script's docstring says what those numbers cannot see.
`tests/test_agent_route_permission_matrix.py` is not in the set: it takes about
40 to 55 seconds on one worker, and on the planted defects tried here it failed only
where the set already fails. To run the set from `backend/`, with the PostgreSQL
variables above:

```bash
PYTHONPATH=. UV_PROJECT_ENVIRONMENT=<scratch>/backend-venv \
  ../.venv/bin/uv run --frozen --all-extras --all-groups python ../scripts/ci/run_early_signal.py
```

On 2026-12-25 it ran 392 tests, 245 on SQLite and 147 on PostgreSQL, in about
half a minute with three workers on an 18-core computer. Two planted defects each
failed it in about 40 seconds: one lets an agent key with only read scopes write
outside `/agent`, the other lets the migration run configure logging from
`alembic.ini`. Neither fails the files of the `heavy` database shard, so among
the backend test shards both first fail when the SQLite `rest` shard ends; the
browser jobs were not run against them. In CI run 51699550560, when the set held
383 tests, the step took 45 seconds and the "Packaging and contracts" job 205
seconds, while the SQLite `heavy` shard job took 820 seconds and the SQLite
`rest` shard job 1228.
