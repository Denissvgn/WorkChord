# Run WorkChord from source

Use Python 3.11–3.13 and Node.js 22 with npm. The commands below use Python 3.12
and start from the repository root.

A SQLite database needs SQLite 3.35 or later, as linked into Python's `sqlite3`
module. Check it with `python3 -c "import sqlite3; print(sqlite3.sqlite_version)"`.

## Install

```bash
python3.12 -m venv .venv
.venv/bin/pip install --require-hashes -r backend/build-requirements.lock
.venv/bin/pip install --require-hashes -r backend/requirements.lock
.venv/bin/pip install --no-build-isolation --no-deps -e ./backend
npm ci --prefix frontend
cp .env.example backend/.env
```

To look at seeded data without configuring anything, use the [demo workspace](demo-workspace.md).

## Configure access

Edit `backend/.env`. Backend settings load `.env` from the process's working
directory; the commands below run the database initializer and API from
`backend/`. The default SQLite database is `backend/workchord.db`.

Generate local application secrets and copy the relevant values into `backend/.env`:

```bash
.venv/bin/python scripts/api_keys/generate_workchord_keys.py
```

Choose an access mode before starting:

- **Managed sign-in:** configure the OIDC provider and operator credentials as
  described in [identity setup](identity-and-recovery.md). For the frontend
  below, use the callback `http://localhost:5173/api/auth/callback`.
- **Isolated local workspace:** explicitly set `WORKCHORD_AUTH_MODE=trusted_local`
  in `backend/.env`. Settings are readable there. Changing them takes either
  operator credentials or a browser confirmed with a one-time local admin code
  (from `python -m app.cli.local_admin_code`, entered under Settings, Access,
  Admin access); see
  [the admin view](identity-and-recovery.md#account-menu-and-the-admin-view).

Changes from a signed-in browser, and admin changes from a trusted-local browser
confirmed with a local admin code, must come from an origin listed in
`CORS_ORIGINS` (a JSON list in `backend/.env`); the trusted-local browser may
also use the server's own address. A change from any other origin is refused with
`request_integrity_required`, `reason: origin_not_allowed` and the `origin` it
came from; a change without the session's request token gives
`reason: csrf_missing`. If you open WorkChord on another address, such as a LAN
host name or another port, add that origin to `CORS_ORIGINS` and restart the
backend.

Personal time recording requires human sign-in and `TIME_ENTRIES_ENABLED=true`;
see [recorded time](time-entries.md).

## Start

Initialize the schema, then run the data repairs that prepare the workspace.
Each command uses its own database role and a one-connection pool.

```bash
DATABASE_PROCESS_ROLE=migration DATABASE_POOL_SIZE=1 DATABASE_MAX_OVERFLOW=0 \
  ./scripts/upgrade_database.sh --no-repairs
DATABASE_PROCESS_ROLE=repair DATABASE_POOL_SIZE=1 DATABASE_MAX_OVERFLOW=0 \
  ./scripts/upgrade_database.sh --repairs-only
```

Start the backend and frontend in separate terminals, each from the repository root:

```bash
(cd backend && ../.venv/bin/uvicorn app.main:app --reload --port 8001)
```

```bash
npm --prefix frontend run dev -- --host localhost
```

Open [localhost:5173](http://localhost:5173). The frontend proxies `/api` to the
backend on port 8001. Backend health and API documentation are available at
[localhost:8001/health](http://localhost:8001/health) and
[localhost:8001/docs](http://localhost:8001/docs).

For managed sign-in, establish the first owner through the
[identity guide](identity-and-recovery.md#establish-ownership-and-grant-access),
then follow the [teamwork quickstart](human-teamwork.md).

## Run the frontend tests

```bash
cd frontend
NODE_OPTIONS="--no-experimental-webstorage" npx vitest run            # whole suite
NODE_OPTIONS="--no-experimental-webstorage" npx vitest run src/pages/TasksPage.test.tsx
```

By default vitest starts one worker per core. When several people or agents
run the suite on one machine, set `WORKCHORD_TEST_WORKERS` so the runs share the
cores instead of competing for them:

```bash
WORKCHORD_TEST_WORKERS=4 NODE_OPTIONS="--no-experimental-webstorage" npx vitest run
```

Agents and reviewers should always set it (4 is a good value; use 2 when more
than three suites run at once) and run focused test files while working, the
whole suite once before they finish. Tests time out after 15 seconds and
`findBy`/`waitFor` wait up to 5 seconds, so a timeout means a test is stuck, not
that the machine is busy: rerun the failing file alone and report both results.
Wrap assertions on state that an effect changes (a URL, a loaded list) in
`waitFor` or a `findBy` query. To test an unsaved-changes route blocker, render
with `renderWithDataRouter` from `src/test/renderWithProviders.tsx`; the
default `renderWithProviders` uses a memory router, where `useBlocker` does not run.

### Share a file with the frontend tests

Continuous integration runs the frontend tests in a scratch copy that holds
`frontend/` and a short list of files from elsewhere in the repository. A test
that reads a file outside `frontend/` (for example
`resolve(process.cwd(), '../config/x.json')`) passes on your machine and fails
there unless the file is on that list. To share a file, add its repository
path to `scripts/ci/shared_frontend_files.json`. The scratch copy step and the
unit tests read that one list, and
`python -m unittest scripts.ci.tests.test_frontend_outside_reads` fails when a
test under `frontend/src` or `frontend/scripts` resolves a path outside
`frontend/` that is not on it. A read of a whole folder with a computed file
name is allowed when the folder holds at least one listed file.

## Integrations and hosting

[External agent integration](external-agent-runtime.md) describes REST/MCP
credentials and runtime setup. Provide the provisioned actor's
`MCP_AGENT_API_KEY` in the process environment, then run local stdio MCP from
`backend/` so it uses the same database and settings as the API:

```bash
(cd backend && ../.venv/bin/workchord-mcp --transport stdio)
```

The [container quickstart](../README.md#get-started) runs a local PostgreSQL
workspace. For shared deployments, use the
[server](runbooks/self-hosted-server-acceptance.md) and
[PostgreSQL](runbooks/postgresql-deployment.md) guides.

## Maintain the LLM wiki

### Install the wiki tool

The wiki in `docs/llm_wiki/` is maintained with llm-wiki 6.2.0: the
`agent-wiki-cli` package and its `llm-wiki-engine` dependency, both at 6.2.0.
Use that version for every command that writes the wiki. An older writer
rewrites records it does not understand, and a newer reader then refuses the
wiki and asks for a complete recovery.

```bash
.venv/bin/pip install "agent-wiki-cli==6.2.0" "llm-wiki-engine==6.2.0"
.venv/bin/llm-wiki --version
```

After installing, refresh the managed agent instructions and
references, and prepare the TypeScript extractor helper (it needs Node.js):

```bash
.venv/bin/llm-wiki upgrade --src-dir . --wiki-dir docs/llm_wiki --agent generic --quality-hints --skills --issue-reporting
.venv/bin/llm-wiki prepare-extractors --src-dir .
```

### Run the writer from a normal checkout

Run every command that writes the wiki from a normal checkout, one whose
`.git` is a directory, for example a fresh `git clone`. Previews
(`sync --dry-run`), `lint` and `ci-check` can run anywhere.

Writers before 6.1.1 had two defects in linked worktrees, where `.git` is a
file. A sync there recorded the working tree as `dirty` even when it was clean
([python-wiki-llm#187](https://github.com/Denissvgn/python-wiki-llm/issues/187)),
so no later preview of the committed wiki reached a fixpoint. They also kept
their locks under the nearest `.git` directory, which for a nested worktree is
the enclosing repository. The 6.1.1 changelog says both are fixed: a sync in
a clean linked worktree records `clean`, a wiki committed with a `dirty` record
is corrected by its next sync, and locks stay in the worktree's own Git
directory. Those fixes have not been verified in this repository. The
full-reconstruction profile below has been qualified from a normal checkout
only, so keep the release refresh there. The workaround for an older writer is
the same normal checkout.

Before a writing run, confirm the checkout with the preflight:

```bash
.venv/bin/python scripts/ci/wiki_lock_root_preflight.py --checkout <checkout>
```

The preflight reads Git metadata only. It prints the lock root that a writer
before 6.1.1 would use and exits non-zero when that root is not the repository
the checkout belongs to. It passes in a normal checkout and refuses a nested
linked worktree. It does not open locks or run the writer.

When the preflight refuses, run the writer from a separate clone that has its
own `.git` directory and shares object storage with the repository:

```bash
git clone --shared <WorkChord repository> <isolated clone directory>
.venv/bin/python scripts/ci/wiki_lock_root_preflight.py --checkout <isolated clone directory>
```

Run the wiki commands from that clone once the preflight passes.

### Replay the wiki from a canonical checkout

A preview (`sync --dry-run`) never reads the extraction cache, while an
ordinary owning `sync` reads it. Before 6.1.1, a list built from a cached
mapping, for example the unresolved keyword settings recorded for a FastAPI
application, could come out in a different order in the two runs. The advisory
`llm-wiki/sync-analysis-v2.payload_hash` then differed and the owning run
rewrote packed objects that the preview did not report. 6.1.1 records the same
commitment in both runs.

Use one full-reconstruction profile for both the preview and the owning run.
It ignores the extraction cache and the reused analysis, so both runs build
their evidence from fresh extraction of identical inputs:

```bash
.venv/bin/python scripts/ci/wiki_lock_root_preflight.py --checkout <checkout>
llm-wiki sync --dry-run --rebuild-cache --rebuild-knowledge --jobs 1 --src-dir . --wiki-dir docs/llm_wiki
llm-wiki sync --rebuild-cache --rebuild-knowledge --jobs 1 --src-dir . --wiki-dir docs/llm_wiki
```

- Run the preflight first and stop if it refuses.
- Review the complete preview, then run the owning command with exactly the same
  arguments minus `--dry-run`. Add the same `--source-selection <profile>`,
  `--cache-dir` and `--helper-cache-dir` values to both commands when the
  repository uses them.
- Do not substitute `--no-cache`: it skips the analysis capture entirely, so the
  run does not produce the evidence commitment that the other modes compare. An ordinary
  `sync` (warm cache) remains valid for everyday maintenance, but do not compare
  its result with a preview.
- Run both commands from a normal checkout (see above). A fresh clone needs its
  own prepared extractor helper: run `llm-wiki prepare-extractors --src-dir .`
  once before the preview.
- Keep `origin` set to `https://github.com/Denissvgn/WorkChord.git`. A
  committed wiki no longer depends on the checkout's path, and a clone whose
  `origin` is a local path keeps the recorded repository identity. A different
  resolvable `origin`, such as a fork's, is still recorded.
- A full run takes roughly ten minutes. Afterwards, run the same preview again
  and confirm it reports no changes, then run `llm-wiki lint --strict --jobs 1`
  and `llm-wiki ci-check --format json --jobs 1` with the same source and wiki
  arguments, and confirm the ownership records are unchanged.

### Team policy

`.llm-wiki/team.json` is the shared wiki policy for everyone who changes the
code, people and agents alike. With it present, `lint` and `ci-check` reject a
wiki directory that differs from the configured one, and the final checks
include:

```bash
.venv/bin/llm-wiki team check --src-dir . --wiki-dir docs/llm_wiki --jobs 1
```

- Canonical page naming is off for now: older retained "Retired source
  member" pages lack the removal record that the naming rule requires. Turn
  `conventions.canonical_naming` on once those pages can be validated or
  released.

#### One writer for the generated wiki

The team policy gives the generated wiki one writer. Only `main` and
`llm-wiki/refresh` may run a writing `sync`:

- Feature branches do not sync or commit generated wiki files.
  `sync --dry-run` still works on every branch. Pages under
  `docs/llm_wiki/guides/` may be edited on any branch.
- On a feature branch, `lint` and `ci-check` report pages that are behind the
  source as pending refresh without failing. To check that a branch left the
  generated files alone:

  ```bash
  .venv/bin/llm-wiki knowledge git-check --wiki-dir docs/llm_wiki --base origin/main
  ```

- Refresh the wiki after each merge to `main`, from a single normal checkout
  with the canonical `origin`. A refresh covers everything merged since the
  last one, so refreshing after every merge usually keeps it under llm-wiki's
  safety limit:

  ```bash
  git switch -C llm-wiki/refresh origin/main
  .venv/bin/llm-wiki sync --prune-storage --verify --jobs 1 --src-dir . --wiki-dir docs/llm_wiki
  ```

  The tool refuses a sync that affects more than 50 source files (it counts new,
  changed, removed and moved files) and reports the file counts. llm-wiki 6.2.0
  has no option to change this limit.
  Do not add `--force` yourself: show the owner the reported file counts and run
  a forced sync only after the owner approves it, each time.

  Review the written pages, then stage the wiki directory, run
  `knowledge git-check --staged`, and deliver it as its own pull request.
  Until it merges, the wiki on `main` describes an earlier commit.
- Check the refresh branch with `lint` and `ci-check` plus `--require-fresh`.

The knowledge store uses the `packed-v4-fine-deflate` format, which keeps each
refresh small in Git. Later syncs keep it, and every reader needs llm-wiki
6.2.0 or later.

Keep `--prune-storage` on refreshes. Without it, superseded storage files pile
up until a forced sync fails with `Recovery catalog exceeds its metadata
bound`
([python-wiki-llm#221](https://github.com/Denissvgn/python-wiki-llm/issues/221)).
In that case, run `knowledge prune-storage` with `--save-plan`, apply the saved
plan with `--apply --plan`, and repeat until it removes nothing.
