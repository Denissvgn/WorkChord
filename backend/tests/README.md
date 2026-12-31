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

The requests that a test sends are also checked for the order in which they
lock rows, up to the commit at their end (`tests/support/lock_order.py`). A test
that fails with "Rows locked in the wrong order" names the route and the
statements. The check knows seven rules; the top of that file says which, and
which wrong orders it does not notice. The order is in
`docs/database-runtime-policy.md`. To let two requests meet at a chosen lock
without depending on speed, use `tests/support/lock_races.py`; see
`tests/test_row_lock_races.py`.

Python's full garbage collection stops a whole test process, for ten seconds and
more late in a long run, while a database goes on counting its limits. It
therefore runs between two tests and never by itself inside one
(`tests/support/garbage.py`). What is alive after it is left out of later
collections. A test that calls `gc.collect()` itself pays for what earlier tests
left; `gc.freeze()` before and `gc.unfreeze()` after keep its later collections
small. `gc.unfreeze()` also releases what the suite has set aside, so the next
collection between two tests looks at all of it again, which can take seconds.

Tests that drive the iteration CLI as a separate process start it with
`tests/support/preloaded_cli.py`. `PreloadedCli` forks each process from a
server that has already imported the CLI, which saves over a second per call;
`InterpreterCli` starts a fresh interpreter.

## The test clock

Every pytest process, each parallel worker included, runs on one clock. It
starts at `TEST_CLOCK_START`, in `tests/support/working_day.py`, and keeps
running, so a test gives the same result on every day. The clock is in place
before application and test modules are read, however pytest is started:
"today" in a test, in a value taken when a module is read and in the
application is the test day. Monotonic clocks are real. The clock comes from
the `time-machine` package of the `test` dependency group; `uv sync
--all-groups` or `pip install -r test-requirements.lock` installs it.

Write a test as if the test day were today: derive dates from `date.today()`,
or write fixed dates that lie before or after the test day as the test means
them to.

A test may move time for itself, with `time_machine.travel(...)` as a context
manager or with `monkeypatch`. After every test the clock is checked: a test
that stops it, leaves another clock running or replaces the time fails, and the
clock is put back for the next one. Move time inside a test or a fixture of
function scope: a fixture of module or session scope that leaves time moved
makes the first test that uses it fail at its end.

### What the clock does not reach

These show the machine's real date, which may lie any distance from the test
day:

| Clock outside | What to do in a test |
| --- | --- |
| Dates that a database computes in SQL, such as SQLite's `date('now')` and PostgreSQL's `now()` | Pass the value in from Python, or compare database values only with each other |
| A program that a test starts, a process that `multiprocessing` spawns included. A forked process keeps the test clock, and a pytest run starts a clock of its own | Hand it the time, or, when it has to use the test's clock, put `child_clock_directory(...)` on its `PYTHONPATH` |
| A container | Give it data that holds on the test day and on any real day, such as a certificate valid for many years around both |
| File times, such as `st_mtime` | Set the times that matter with `os.utime` |
| Libraries with a compiled clock of their own, such as Pydantic's past and future date types or a certificate check in a TLS handshake; `time.clock_gettime` with a clock other than `CLOCK_REALTIME`; code that asks for the real clock on purpose (`time_machine.escape_hatch`) | Do not compare what they say with the test clock |

### Moving the test day

The day does not expire and need not follow the calendar. Move it only for a
reason, for example when the seeded calendars and the dates in the tests move
to another year, or when something outside the clock refuses the distance.
Change `TEST_CLOCK_START`, the only place that holds it, then run the whole
suite on both databases and correct the tests that name dates.

## Before you push

This is the list for a push or a pull request. Run it from the checkout root.
The commands work in zsh and bash as written.

1. Commit, then run `git fetch origin`. The selection reads committed changes only.
2. Start a disposable PostgreSQL of your own, in the shell that runs the next
   step. The container is named after `LANE` when you run
   [several lanes](../../docs/local-development.md#run-several-lanes-on-one-machine),
   and the commands use only the id that your own `docker run` returned. If Docker
   says that the name is taken, that container is not yours: leave it alone, set
   `CHECKS_PG_NAME` to another name, without changing `LANE`, and run this step
   again. A shell that already holds an id starts no second container.

   ```bash
   if [ -n "${CHECKS_PG:-}" ]; then
     echo "This shell already holds the container $CHECKS_PG: stop it first."
   else
     CHECKS_PG=$(docker run -d --rm --name "${CHECKS_PG_NAME:-${LANE:-workchord}-checks-pg}" -e POSTGRES_PASSWORD=pw -p 127.0.0.1::5432 postgres:18.4-bookworm) &&
       until docker exec "$CHECKS_PG" pg_isready -q -h 127.0.0.1 -U postgres; do sleep 1; done
   fi
   ```

3. Run the backend tests that your change selects and the CI helper tests. The
   `&&` keeps a failure of the first in the exit status.

   ```bash
   CHECKS_PG_ADDRESS=$(docker port "$CHECKS_PG" 5432) &&
     DEPLOYMENT_ENVIRONMENT=test POSTGRES_ADMIN_URL="postgresql+psycopg://postgres:pw@$CHECKS_PG_ADDRESS/postgres" scripts/ci/run_backend_checks.sh selected -- -n 4 &&
     scripts/ci/run_backend_checks.sh helpers
   ```

   Then stop your container, after a failure too:

   ```bash
   docker stop "$CHECKS_PG" && CHECKS_PG=
   ```

   If the container is already gone, so that this fails, run `CHECKS_PG=` alone.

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
spaces and pass pytest options after `--`. `--checkout PATH` runs another
checkout instead of your own, and `--evidence FOLDER` keeps the reports with a
record of commit and platform ([One plan for every runner](#one-plan-for-every-runner)). The `helpers` command also requires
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

A change to a schema, and a file outside the areas that the selector lists by
name (`KNOWN_FOLDERS`, `KNOWN_FILES`), select the whole suite. Directly under
`backend/` only the listed files are known. A new file in another known folder is
traced by the graph alone: when no test names or imports it, only the always-run
set is selected.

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

## One plan for every runner

`check_plan.py` writes one plan for a pair of commits: what CI runs, what the
local CI planner runs in Docker, and what the list above asks for on the machine
where you work. It asks the code that decides today and adds the reason for each
answer. It only reports. No runner reads the plan, and a smaller run is shown and
never applied.

```bash
scripts/ci/run_backend_checks.sh plan --output /tmp/plan.json
scripts/ci/run_backend_checks.sh selected --evidence /tmp/native/backend -- -n 4
scripts/ci/run_backend_checks.sh helpers --evidence /tmp/native/helpers
scripts/ci/run_backend_checks.sh runner --evidence /tmp/native/frontend -- --scope frontend
scripts/ci/run_backend_checks.sh compare --plan /tmp/plan.json --native /tmp/native --output /tmp/report.json
```

`--base REF` names another base than `origin/main`; give `compare` the same one.
For a commit that is not checked out here, add `--checkout PATH` with a clean
checkout of it to every command. Keep plans, evidence and reports outside the
checkouts.

CI writes the plan of each code change into the summary of the "Packaging and
contracts" job and into its artifact. To compare a finished run, save its records
and every artifact in a folder of its own. A repeated run can have two artifacts
of one name, which `gh run download` does not keep apart:

```bash
RUN=<run id>; mkdir -p "/tmp/hosted/$RUN/artifacts" && cd "/tmp/hosted/$RUN"
gh api "repos/{owner}/{repo}/actions/runs/$RUN" > run.json
gh api "repos/{owner}/{repo}/actions/runs/$RUN/jobs?filter=all&per_page=100" > jobs.json
for ID in $(gh api "repos/{owner}/{repo}/actions/runs/$RUN/artifacts?per_page=100" --jq '.artifacts[].id'); do
  gh api "repos/{owner}/{repo}/actions/artifacts/$ID/zip" > "$ID.zip" && unzip -q "$ID.zip" -d "artifacts/$ID"
done
```

Run `gh` inside the repository or replace `{owner}/{repo}`. Then add
`--hosted /tmp/hosted/<run id>` to `compare`.

A pull request run tests a merge of the base branch and the pull request, not the
head itself. Every `receipt.json` of the run names that commit as `revision`.
In your repository, fetch it and plan it in a checkout of its own. This holds also when the base
branch has moved since your last fetch, because the plan then takes the base from
the merge:

```bash
MERGE=<revision in the receipts>; HEAD_OF_PR=<head commit of the pull request in that run>
git fetch origin "$MERGE" && git worktree add --detach /tmp/merge "$MERGE"
scripts/ci/run_backend_checks.sh plan --checkout /tmp/merge --candidate "$HEAD_OF_PR" --output /tmp/merge-plan.json
scripts/ci/run_backend_checks.sh compare --checkout /tmp/merge --plan /tmp/merge-plan.json --hosted "/tmp/hosted/$RUN"
```

A plan of the head itself fits only while the base branch has not moved. For that,
save the record of the merge as `<commit>.json`
(`gh api repos/{owner}/{repo}/git/commits/<commit>`) in a folder and pass that with
`--commits`. A pull request run of documentation keeps no
artifact that names this commit, so it cannot be verified; the push run after the
merge can. `--docker` takes the bundle of
`qualify_iteration_job.py`. A push of documentation needs `--predecessor` with
the saved run of the commit before, for `plan` and for `compare`.

`compare` gives each check of the environments you name a result. Only `passed`
counts. `skipped`, `missing`, `incomplete`, `unmet` (a tool was not there),
`other_revision`, `other_platform`, `unclassified` and `failed` do not. It exits
with 0 when every required check of these environments passed, with 1 when not,
and with 2 for a stale plan or evidence it cannot read. An environment that you
do not name is reported as not compared.

Evidence that is not there never makes an answer better. Every run lists the files
it left, with their digests, and a check passes only when its own reports are in
that list and every listed file is unchanged; otherwise it is `incomplete`. So keep
an artifact whole, logs included. A database shard also needs its list of cases,
which must name the cases of the report, and both shards together must be the
collection that they name. The other reports must hold as many cases as their run
counted. A record of jobs that belongs to another run, or that
does not hold all jobs of its run, is refused with exit 2.

Two things are absent for a good reason. A run without shards or parts has no list
of them, and before 2026-12-28 the frontend's node tests ran inside its unit tests,
which the report then says. When the first attempt of a repeated run is not in the
records, the report says that too.

A local run counts for the platform it ran on. `compare` expects the platform of
the machine it runs on; name another one with `--native-platform`, such as
`Linux/x86_64`. The hosted platform is the runner of the workflow, the Docker
platform the one that the planner asks for.

What the plan does not prove:

- Exit 0 covers the named environments only. It is not a release approval.
- The frontend is asked for by changed paths. A refusal code that is added
  anywhere else than in `refusal_next_steps.py` or the shared `config/` files is
  not recognized.
- Android, deployment acceptance and the PostgreSQL qualification have their own
  procedures.
- The "Packaging and contracts" job and the gates leave no receipt. Their checks
  rest on the steps in the record of jobs, and the report says "no case count".
  The artifact `workchord-qualification-contracts` is not looked at: that it is
  missing changes nothing, and that it is there proves nothing.
- Files are counted as run when one of their cases ran. Only the shards in CI list
  the cases that were collected; a local run does not. Whether the cases test
  the right thing is for the review.

**Approvals of a smaller run** are recorded apart from all reports, in
`config/test-plan-approvals.json`. It is empty: every mandatory check stays. An
entry names what may be left out and in which environment, the `policy_sha256` of
the plan, the SHA-256 of the comparison reports it rests on, who approved it,
when, and where that approval was given. Only the project owner approves, in a
pull request of its own. No tool reads or writes the file. An approved smaller run
still needs a reviewed change of the workflow or the selector.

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
