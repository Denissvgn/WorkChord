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
NODE_OPTIONS="--no-experimental-webstorage" npx vitest run            # every vitest file
NODE_OPTIONS="--no-experimental-webstorage" npx vitest run src/pages/TasksPage.test.tsx
```

By default vitest starts one worker per core. When several people or agents
run the suite on one machine, set `WORKCHORD_TEST_WORKERS` so the runs share the
cores instead of competing for them:

```bash
WORKCHORD_TEST_WORKERS=4 NODE_OPTIONS="--no-experimental-webstorage" npx vitest run
```

Agents and reviewers should always set it (4 is a good value; use 2 when more
than three suites run at once) and run focused test files while working.
`npx vitest run` is not the whole frontend check: it leaves out the navigation
and script tests, the build and lint. Before you push or finish, run the checks
in [Before you push](../backend/tests/README.md#before-you-push). Tests time out
after 15 seconds and `findBy`/`waitFor` wait up to 5 seconds, so a timeout means
a test is stuck, not that the machine is busy: rerun the failing file alone and
report both results.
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
`.venv/bin/python -m unittest scripts.ci.tests.test_frontend_outside_reads` fails when a
test under `frontend/src` or `frontend/scripts` resolves a path outside
`frontend/` that is not on it. It sees `resolve` and `join` calls that start at
`process.cwd()` or `__dirname`, and `new URL(..., import.meta.url)`. Other
forms, such as `readFileSync('../config/x.json')` or an import of a file from
outside, pass it and fail only in continuous integration. A read of a whole
folder with a computed file name is allowed when the folder holds at least one
listed file.

### Frontend checks in continuous integration

Continuous integration runs the frontend checks as three jobs, each on its own
machine: `Frontend checks (1 of 3)`, `(2 of 3)` and `(3 of 3)`. Each runs a
third of the vitest files, as `vitest --shard` divides them, and one other
step: part 1 lint, part 2 the build, part 3 the navigation and script tests.
Before its tests a part fails when a test file would run in no part or in two,
or when neither vitest nor a script of `pretest:run` would run it. After them it
fails unless it ran exactly its own files.

Wait for `Source and build checks`, which stands for every other check of the CI
run. A list without a red frontend check is not a pass before that check is
green. **Re-run failed jobs** repeats a failed part without the parts that
passed, and then that check.

To run the vitest files of one part on your machine (the navigation and script
tests run first, as with every `test:run`):

```bash
NODE_OPTIONS="--no-experimental-webstorage" npm --prefix frontend run test:run -- --shard=2/3
```

A part shows a warning on the run when a step, or the time budget of the whole
run, reaches 60% of its limit. When a limit stops it, the error names the limit
and lists the test files that were running or had not started, apart from those
that had failed. The job summary of the part has these lists and the slowest
test files, and the artifact `frontend-part-N-<commit>` holds the logs.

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

### Let the server read GitHub

WorkChord shows the state of a linked pull request from two sources: signed
webhooks that GitHub sends, and reads that the server makes itself. The server
reads for **Refresh** on a task's link, for **Run catch-up**, and to check the
candidate when an agent reviewer passes work or when manual provenance is
recorded.

The server reads only when an operator has set it up. Otherwise each of these
actions is refused with the code `github_reads_not_configured` before any
request is made, and the saved status stays as it is.

**An upgrade stops the reads of a server that has no token.** Earlier versions
read public repositories without one. After the upgrade such a server reads
nothing from GitHub until you make one of these choices. WorkChord does not make
it for you:

| Choice | Settings → GitHub | Environment |
| --- | --- | --- |
| A token, for private and public repositories | **Replace GitHub token** | `GITHUB_TOKEN` |
| No token, only public repositories; GitHub allows few such requests per hour | **Read public repositories without a token** | `GITHUB_ANONYMOUS_READS=true` |

A token is used even when reads without one are allowed. A token that consists
only of spaces or line breaks counts as no token. An API address alone does not
turn reads on. A value saved in Settings takes the place of the one from the
environment. A [demo workspace](demo-workspace.md) never reads GitHub, whatever
is set. Webhooks need neither choice, only their secret
(`GITHUB_WEBHOOK_SECRET`).

An answer of 401 or 403 from GitHub, for example for a wrong token, is an error
of the read. It is shown on the link as "GitHub returned 401".

Without reads:

- Work whose delivery is a pull request, or a commit range on GitHub, cannot get
  an agent reviewer's pass. The reviewer gets HTTP 409
  `github_reads_not_configured`, nothing is recorded, and the review stays
  assigned. A workspace owner or operator sets up one of the two choices; then
  the reviewer sends the same verdict again. A rejection needs no read.
- Manual provenance for such work is refused in the same way.
- A task that waits for its merge needs a webhook that delivers the merge.
  Without a webhook it waits until reads are set up, and the task says so. After
  the merge is delivered, a task that a person or an operator accepted closes by
  itself. A task that an agent reviewer passed stays Implemented until that
  reviewer closes it, which needs no read.

To see what a server does, ask it with the admin key:

```bash
curl -s -H "X-Admin-API-Key: $WORKCHORD_ADMIN_API_KEY" "$WORKCHORD_URL/api/system-settings" \
  | python3 -c 'import json, sys; print(json.load(sys.stdin)["github"]["reads"])'
```

- `token`: it reads with a token.
- `anonymous`: it reads public repositories without a token.
- `off`: it does not read GitHub.
- `demo`: it is a demo workspace and never reads GitHub.
- `None`: the saved GitHub settings cannot be read, for example after the
  encryption key was changed. Save them again.

## Maintain the LLM wiki

### Install the wiki tool

The wiki in `docs/llm_wiki/` is maintained with llm-wiki 6.5.0. Install
`agent-wiki-cli` and its `llm-wiki-engine` dependency at that version.
Use that version for every command that writes the wiki. An older writer
rewrites records it does not understand, and a newer reader then refuses the
wiki and asks for a complete recovery.

```bash
.venv/bin/pip install "agent-wiki-cli==6.5.0" "llm-wiki-engine==6.5.0"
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
only, so keep the writer refresh there. The workaround for an older writer is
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

The team policy names `main` as trunk and `llm-wiki/refresh` as its sole writer
branch. WorkChord delivers generated refreshes by pull request from that branch.

- Feature branches do not sync or commit generated wiki files.
  `sync --dry-run` still works on every branch. Pages under
  `docs/llm_wiki/guides/` may be edited on any branch.
- On a feature branch, `lint` and `ci-check` report pages that are behind the
  source as pending refresh without failing. To check that a branch left the
  generated files alone:

  ```bash
  .venv/bin/llm-wiki knowledge git-check --wiki-dir docs/llm_wiki --base origin/main
  ```

#### Refresh after a main merge

1. After each source merge to `main`, the merge coordinator hands its full
   landed SHA to the wiki writer. Identify each landing on the first-parent
   history of `main` and compare it with its first parent (`git diff
   --name-status <landing-sha>^1 <landing-sha>`). A landing confined to generated
   wiki files is wiki-only. Check its recorded source coverage without starting
   another refresh. Every other landing, including edits to wiki guides, counts
   as a source merge.
2. The writer uses a clean normal checkout with the canonical WorkChord
   `origin`, a prepared extractor helper, and one refresh in progress at a
   time. Fetch `main`, record its full SHA and the latest source merge SHA if
   they differ, and start from that exact main tip. With the writer branch name
   available, run:

   ```bash
   git fetch origin
   main_sha=$(git rev-parse --verify origin/main)
   git switch --no-track -c llm-wiki/refresh "$main_sha"
   git status -sb
   git for-each-ref --format='%(refname:short) %(upstream:short)' refs/heads/llm-wiki/refresh
   ```

   Verify the new branch has no upstream. If an earlier handoff is pending,
   reconcile it before reusing the branch name. Run the
   [checkout preflight](#run-the-writer-from-a-normal-checkout) before syncing.
3. Preview the incremental refresh and keep its output with the handoff
   evidence. Record the reported counts for new, changed, metadata-only and
   removed source files, along with other affected paths, infrastructure,
   warnings and any guard totals the preview reports.

   ```bash
   .venv/bin/llm-wiki sync --dry-run --prune-storage --jobs 1 --src-dir . --wiki-dir docs/llm_wiki
   ```

   Stop if the preview flags a need for `--force`, even on exit zero, or if
   sync refuses on size. The source guard trips above 50 affected source files
   or, for manifests with at least 10 sources, above 30%. Send the owner the
   source SHA, the reported counts and any refusal text. Use `--force` only
   after the owner reviews the counts and separately approves the exact
   checkout, wiki, helper and source inputs. If any of these change, preview
   again and get fresh approval before forcing.
4. Confirm the previewed source SHA is still current before proceeding. If
   the preview reports no changes, run the read-only freshness check below
   on `main` and record the passing result against that source SHA as a
   completed handoff. When the preview reports changes and the run is cleared
   to proceed, run the preview command with `--dry-run` replaced by `--verify`.
   Review the generated changes and require `knowledge git-check` to report
   `git-eligible` before staging the wiki changes. Run
   `knowledge git-check --wiki-dir docs/llm_wiki --staged`,
   `lint --strict --require-fresh`, and `ci-check --require-fresh` for the same
   wiki before delivering a separate wiki pull request. Include the full source
   merge SHA and the separate refresh commit SHA in the pull request. Record the
   landed refresh SHA in the handoff once it merges.
5. Before merging the refresh, compare its source SHA against the latest
   source merge on `main` again. If another source merge landed, repeat the
   handoff from the new main tip. Check any intervening wiki-only changes
   against the refresh before merging. After it lands, confirm freshness on
   `main`.

#### Confirm the wiki on main

From a clean checkout of the current `origin/main`, require the source SHA in
the completed writer handoff to match the latest source merge SHA. If the
handoff produced a refresh commit, confirm its landed SHA is in `main`'s
history with `git merge-base --is-ancestor <landed-refresh-sha> <main-sha>`.
A newer source merge makes the handoff pending, even when a wiki-only merge
landed after it. Require the read-only check to pass on that same main revision:

```bash
.venv/bin/llm-wiki ci-check --require-fresh --jobs 1 --src-dir . --wiki-dir docs/llm_wiki
```

The knowledge store uses the `packed-v4-fine-deflate` format, which keeps each
refresh small in Git. Later syncs keep it, and every reader needs llm-wiki
6.2.0 or later.

Keep `--prune-storage` on refreshes. Without it, superseded storage files pile
up until a forced sync fails with `Recovery catalog exceeds its metadata
bound`
([python-wiki-llm#221](https://github.com/Denissvgn/python-wiki-llm/issues/221)).
In that case, run `knowledge prune-storage` with `--save-plan`, apply the saved
plan with `--apply --plan`, and repeat until it removes nothing.
