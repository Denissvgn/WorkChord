# GitHub Actions: CI

**Path:** `.github/workflows/ci.yml`
**Type:** `github_actions`

## Triggers

- `pull_request`
- `push`
- `workflow_dispatch`

## Jobs

| Job | Display Name | Runs On | Needs | Steps |
|---|---|---|---|---:|
| `changes` | `Change scope` | `ubuntu-24.04` | — | 2 |
| `docs` | `Documentation checks` | `ubuntu-24.04` | `changes` | 3 |
| `packaging` | `Packaging and contracts` | `ubuntu-24.04` | `changes` | 17 |
| `sqlite_shards` | `Backend (sqlite, ${{ matrix.shard }})` | `ubuntu-24.04` | `changes` | 9 |
| `postgresql_shards` | `Backend (postgresql, ${{ matrix.shard }})` | `ubuntu-24.04` | `changes` | 9 |
| `sqlite` | `Backend (sqlite)` | `ubuntu-24.04` | `changes`, `sqlite_shards` | 1 |
| `postgresql` | `Backend (postgresql)` | `ubuntu-24.04` | `changes`, `postgresql_shards` | 1 |
| `frontend` | `Frontend checks (${{ matrix.part }} of 3)` | `ubuntu-24.04` | `changes` | 6 |
| `clients` | `Browser and Android checks` | — | `changes` | 0 |
| `build` | `Source and build checks` | `ubuntu-24.04` | `changes`, `docs`, `packaging`, `sqlite_shards`, `postgresql_shards`, `sqlite`, `postgresql`, `frontend`, `clients` | 1 |

### changes

- `actions/checkout@3d3c42e5aac5ba805825da76410c181273ba90b1` - uses `actions/checkout@3d3c42e5aac5ba805825da76410c181273ba90b1`
- `Classify the changed files` - runs `cd scripts/ci python3 classify_change_scope.py \| tee -a "$GITHUB_OUTPUT"`

### docs

- `actions/checkout@3d3c42e5aac5ba805825da76410c181273ba90b1` - uses `actions/checkout@3d3c42e5aac5ba805825da76410c181273ba90b1`
- `Validate PostgreSQL operator documentation` - runs `python3 scripts/ci/check_postgresql_documentation.py`
- `Check links in the changed Markdown files` - runs `python3 scripts/ci/check_markdown_links.py`

### packaging

- `actions/checkout@3d3c42e5aac5ba805825da76410c181273ba90b1` - uses `actions/checkout@3d3c42e5aac5ba805825da76410c181273ba90b1`
- `actions/setup-python@6d4fd22b20465ccc0f7354476588e8df7c9ca0e0` - uses `actions/setup-python@6d4fd22b20465ccc0f7354476588e8df7c9ca0e0`
- `actions/setup-node@8fccf151e3ba8038c300f83b40c8fd1e94f9c5ce` - uses `actions/setup-node@8fccf151e3ba8038c300f83b40c8fd1e94f9c5ce`
- `Set up native PostgreSQL` - uses `./.github/actions/native-postgres`
- `Create the project environment` - runs `python -m venv .venv`
- `Install the backend` - runs `.venv/bin/pip install --require-hashes -r backend/build-requirements.lock .venv/bin/pip install --require-hashes -r backend/requirements.lock .venv/bin/pip install --require-hashes -r backend/test-requirements.lock .venv/bin/pip install --no-build-isolation --no-deps -e ./backend`
- `Validate native runtime helpers` - runs `.venv/bin/python -m unittest discover -s scripts/ci/tests -v`
- `Validate the backend wheel boundary` - runs `wheel_dir="$(mktemp -d)" .venv/bin/pip wheel --no-build-isolation --no-deps --wheel-dir "$wheel_dir" ./backend .venv/bin/python - "$wheel_dir" backend/app/migrations <<'PY' from pathlib import Path from sys import argv from zipfile import ZipFile wheels = sorted(Path(argv[1]).glob("*.whl")) if len(wheels) != 1: raise SystemExit(f"Expected one backend wheel, found: {wheels}") with ZipFile(wheels[0]) as archive: members = set(archive.namelist()) required = { "app/__init__.py", "app/build_identity.py", "app/main.py", "app/mcp_server.py", "app/cli/worker.py", "app/cli/cutover.py", "app/cli/closeout.py", "app/cli/server_acceptance.py", "app/autonomy/server_acceptance.py", "app/database_migration/cutover.py", "app/database_migration/closeout.py", "app/database_migration/postgresql-cutover-execution-v1.schema.json", "app/database_migration/postgresql-postcutover-publication-input-v1.schema.json", "app/database_migration/postgresql-closeout-observations-v1.schema.json", "app/autonomy/contracts/postgresql/contract-manifest-v1.json", "app/autonomy/contracts/postgresql/autonomous-dag-v1.json", "app/autonomy/contracts/postgresql/status-rules-v1.json", "app/autonomy/contracts/postgresql/postgresql-capacity-contract-v1.json", "app/autonomy/contracts/postgresql/postgresql-data-lifecycle-policy-v1.json", "app/autonomy/contracts/postgresql/postgresql-load-result-v1.schema.json", "app/autonomy/contracts/postgresql/postgresql-precutover-qualification-v1.schema.json", "app/autonomy/contracts/postgresql/postgresql-resilience-observations-v1.schema.json", "app/config/scheduling_rules.yaml", } source_migrations = Path(argv[2]) required_migrations = { f"app/migrations/{path.relative_to(source_migrations).as_posix()}" for path in source_migrations.rglob("*") if path.is_file() and "__pycache__" not in path.parts } required.update(required_migrations) missing = sorted(required - members) if missing: raise SystemExit(f"Missing backend wheel members: {missing}") unexpected = sorted( name for name in members if ( name.startswith("alembic/") or name == "alembic.ini" or "__pycache__/" in name or name.endswith(".pyc") ) ) if unexpected: raise SystemExit( f"Top-level Alembic resources unexpectedly included: {unexpected}" ) PY wheel="$(find "$wheel_dir" -maxdepth 1 -name '*.whl' -print -quit)" installed_wheel_venv="$(mktemp -d)" python -m venv "$installed_wheel_venv" "$installed_wheel_venv/bin/pip" install --require-hashes -r backend/requirements.lock "$installed_wheel_venv/bin/pip" install --no-deps "$wheel" ( cd "$(mktemp -d)" export DATABASE_URL="sqlite+aiosqlite:///./workchord.db" "$installed_wheel_venv/bin/python" - <<'PY' from app.main import app from app.autonomy.contracts.postgresql import load_postgresql_contract_bundle from app.services.upgrade_service import head_revision, run_alembic_upgrade assert app.title == "WorkChord API" bundle = load_postgresql_contract_bundle() assert len(bundle.members) == 7 assert bundle.archive_verified is False assert bundle.blocker_codes == ("immutable-contract-archive-unavailable",) before, _, after = run_alembic_upgrade(backup=False, run_repairs=False) assert before.state == "empty" assert after.is_current assert after.current_revision == head_revision() PY "$installed_wheel_venv/bin/workchord-mcp" --help >/dev/null "$installed_wheel_venv/bin/workchord-worker" --help >/dev/null "$installed_wheel_venv/bin/workchord-db-migrate" --help >/dev/null "$installed_wheel_venv/bin/workchord-db-cutover" --help >/dev/null "$installed_wheel_venv/bin/workchord-db-closeout" --help >/dev/null "$installed_wheel_venv/bin/workchord-agent-preflight" --help >/dev/null "$installed_wheel_venv/bin/workchord-server-acceptance" --help >/dev/null ) "$installed_wheel_venv/bin/python" \ scripts/ci/installed_wheel_postgresql_qualification.py \ --admin-url "$POSTGRES_ADMIN_URL"`
- `Validate Python source and migrations` - runs `PYTHONPYCACHEPREFIX=/tmp/workchord-pycache .venv/bin/python -m compileall -q backend/app scripts (cd backend && PYTHONPYCACHEPREFIX=/tmp/workchord-pycache ../.venv/bin/alembic -c app/migrations/alembic.ini heads) PYTHONDONTWRITEBYTECODE=1 PYTHONPATH=backend .venv/bin/python -c "from app.main import app; assert app.title == 'WorkChord API'; assert app.version == '1.14.2'" .venv/bin/python scripts/generate_client_contract.py --check .venv/bin/python scripts/generate_client_contract.py --contract admin --check .venv/bin/python scripts/generate_mobile_contract_fixtures.py --check .venv/bin/python scripts/generate_agent_team_contract.py --output /tmp/agent-team-master-v1.schema.json .venv/bin/python scripts/generate_agent_team_report_contract.py --output /tmp/agent-team-setup-report-v1.schema.json`
- `Validate the PostgreSQL qualification harness contract` - runs `qualification_dir="$(mktemp -d)" PYTHONPATH=backend .venv/bin/python scripts/load/seed.py \ --profile full \ --dry-run \ --manifest "$qualification_dir/full-seed-plan.json" for profile in human_peak_v1 mixed_peak_v1 connection_surge_v1 external_llm_wait_v1; do PYTHONPATH=backend .venv/bin/python scripts/load/run.py \ --profile "$profile" \ --phase dry \ --base-url http://127.0.0.1:8001 \ --authorize-host 127.0.0.1:8001 \ --environment test \ --output "$qualification_dir/$profile-dry.json" done cp -R "$qualification_dir" /tmp/workchord-qualification-contracts PYTHONPATH=backend .venv/bin/python \ scripts/ci/check_model_aware_routing_closeout.py \ --require-tracked \ --output /tmp/workchord-qualification-contracts/model-aware-routing-closeout.json`
- `Validate PostgreSQL operator documentation` - runs `.venv/bin/python scripts/ci/check_postgresql_documentation.py`
- `Write the check plan` - runs `plan=/tmp/workchord-qualification-contracts/check-plan.json mkdir -p "$(dirname "$plan")" text="$(mktemp)" # perl ends the command after 180 seconds. Its output goes to a file, so that no child can hold the step. if perl -e 'alarm shift; exec @ARGV or die' 180 .venv/bin/python scripts/ci/check_plan.py plan \ --base "$BASE_SHA" --candidate "$HEAD_SHA" --event "$EVENT_NAME" --output "$plan.new" > "$text" 2>&1; then mv "$plan.new" "$plan" tee -a "${GITHUB_STEP_SUMMARY:-/dev/null}" < "$text" else rm -f "$plan.new" echo "::warning::No check plan within 180 seconds: $(tail -n 1 "$text")" fi`
- `Upload the qualification harness contracts` - uses `actions/upload-artifact@cf430e030ddbb5b0abf93d22962f4752f3646cd9`
- `Validate agent role packages` - runs `# Strict validation first on every branch; the archive build and the adapter # diff run whenever it passes. An ordinary branch whose strict validation # fails falls back to lenient validation, which accepts expected baseline # drift (a skill-text edit without a version bump) and still fails on any # other defect. Main and release branches (release/*, release-*) never fall back. strict_steps() { .venv/bin/python scripts/build_agent_skills.py build --output-dir /tmp/workchord-agent-skills rm -rf /tmp/workchord-adapters .venv/bin/python scripts/build_agent_skills.py build-adapters --output-dir /tmp/workchord-adapters diff -ru adapters /tmp/workchord-adapters } case "$BRANCH_NAME" in main\|release/*\|release-*) .venv/bin/python scripts/build_agent_skills.py validate strict_steps ;; *) if .venv/bin/python scripts/build_agent_skills.py validate; then strict_steps else echo "::warning::Strict validation failed; falling back to lenient validation for $BRANCH_NAME" .venv/bin/python scripts/build_agent_skills.py validate --skills-only --branch "$BRANCH_NAME" fi ;; esac`
- `Validate the local Compose profile` - runs `docker compose config --quiet docker compose \ -f docker-compose.yml \ -f docker-compose.server.yml \ --profile autonomy \ config --quiet`
- `Run the early backend signal` - runs `.venv/bin/python scripts/ci/run_early_signal.py`
- `Stop the job-owned PostgreSQL cluster` - runs `python3 scripts/ci/postgres_runtime.py stop --bin-dir /usr/lib/postgresql/18/bin --data-dir "$RUNNER_TEMP/workchord-postgresql"`

### sqlite_shards

- `Reserve cleanup and artifact time` - runs `python3 - <<'PYTHON' import os import time deadline = time.time() + int(os.environ["JOB_BUDGET_MINUTES"]) * 60 - 180 with open(os.environ["GITHUB_ENV"], "a") as output: output.write(f"WORKCHORD_CI_DEADLINE_EPOCH={deadline}\n") PYTHON`
- `actions/checkout@3d3c42e5aac5ba805825da76410c181273ba90b1` - uses `actions/checkout@3d3c42e5aac5ba805825da76410c181273ba90b1`
- `actions/setup-python@6d4fd22b20465ccc0f7354476588e8df7c9ca0e0` - uses `actions/setup-python@6d4fd22b20465ccc0f7354476588e8df7c9ca0e0`
- `Set up native PostgreSQL` - uses `./.github/actions/native-postgres`
- `Install the backend` - runs `python -m venv .venv .venv/bin/pip install --require-hashes -r backend/build-requirements.lock .venv/bin/pip install --require-hashes -r backend/requirements.lock .venv/bin/pip install --require-hashes -r backend/test-requirements.lock .venv/bin/pip install --no-build-isolation --no-deps -e ./backend`
- `Run the selected database suite` - runs `.venv/bin/python scripts/ci/run_disposable_checks.py --scope ${{ matrix.scope }} --shard ${{ matrix.shard }} --timeout-seconds ${{ matrix.work_seconds }} --output /tmp/workchord-backend-results`
- `Record the verified partition` - runs `fingerprint=$(.venv/bin/python -c 'import json; print(json.load(open("/tmp/workchord-backend-results/shard.json"))["inventory_sha256"])') echo "${{ matrix.shard }}=$fingerprint" >> "$GITHUB_OUTPUT"`
- `Upload database results and durations` - uses `actions/upload-artifact@cf430e030ddbb5b0abf93d22962f4752f3646cd9`
- `Stop the job-owned PostgreSQL cluster` - runs `python3 scripts/ci/postgres_runtime.py stop --bin-dir /usr/lib/postgresql/18/bin --data-dir "$RUNNER_TEMP/workchord-postgresql"`

### postgresql_shards

- `Reserve cleanup and artifact time` - runs `python3 - <<'PYTHON' import os import time deadline = time.time() + int(os.environ["JOB_BUDGET_MINUTES"]) * 60 - 180 with open(os.environ["GITHUB_ENV"], "a") as output: output.write(f"WORKCHORD_CI_DEADLINE_EPOCH={deadline}\n") PYTHON`
- `actions/checkout@3d3c42e5aac5ba805825da76410c181273ba90b1` - uses `actions/checkout@3d3c42e5aac5ba805825da76410c181273ba90b1`
- `actions/setup-python@6d4fd22b20465ccc0f7354476588e8df7c9ca0e0` - uses `actions/setup-python@6d4fd22b20465ccc0f7354476588e8df7c9ca0e0`
- `Set up native PostgreSQL` - uses `./.github/actions/native-postgres`
- `Install the backend` - runs `python -m venv .venv .venv/bin/pip install --require-hashes -r backend/build-requirements.lock .venv/bin/pip install --require-hashes -r backend/requirements.lock .venv/bin/pip install --require-hashes -r backend/test-requirements.lock .venv/bin/pip install --no-build-isolation --no-deps -e ./backend`
- `Run the selected database suite` - runs `.venv/bin/python scripts/ci/run_disposable_checks.py --scope ${{ matrix.scope }} --shard ${{ matrix.shard }} --timeout-seconds ${{ matrix.work_seconds }} --output /tmp/workchord-backend-results`
- `Record the verified partition` - runs `fingerprint=$(.venv/bin/python -c 'import json; print(json.load(open("/tmp/workchord-backend-results/shard.json"))["inventory_sha256"])') echo "${{ matrix.shard }}=$fingerprint" >> "$GITHUB_OUTPUT"`
- `Upload database results and durations` - uses `actions/upload-artifact@cf430e030ddbb5b0abf93d22962f4752f3646cd9`
- `Stop the job-owned PostgreSQL cluster` - runs `python3 scripts/ci/postgres_runtime.py stop --bin-dir /usr/lib/postgresql/18/bin --data-dir "$RUNNER_TEMP/workchord-postgresql"`

### sqlite

- `Require two successful shards of the same test collection` - runs `[[ "$SHARDS" == success && "$HEAVY" =~ ^[0-9a-f]{64}$ && "$HEAVY" == "$REST" ]]`

### postgresql

- `Require two successful shards of the same test collection` - runs `[[ "$SHARDS" == success && "$HEAVY" =~ ^[0-9a-f]{64}$ && "$HEAVY" == "$REST" ]]`

### frontend

- `Reserve cleanup and artifact time` - runs `python3 - <<'PYTHON' import os import time deadline = time.time() + int(os.environ["JOB_BUDGET_MINUTES"]) * 60 - 180 with open(os.environ["GITHUB_ENV"], "a") as output: output.write(f"WORKCHORD_CI_DEADLINE_EPOCH={deadline}\n") PYTHON`
- `actions/checkout@3d3c42e5aac5ba805825da76410c181273ba90b1` - uses `actions/checkout@3d3c42e5aac5ba805825da76410c181273ba90b1`
- `actions/setup-python@6d4fd22b20465ccc0f7354476588e8df7c9ca0e0` - uses `actions/setup-python@6d4fd22b20465ccc0f7354476588e8df7c9ca0e0`
- `actions/setup-node@8fccf151e3ba8038c300f83b40c8fd1e94f9c5ce` - uses `actions/setup-node@8fccf151e3ba8038c300f83b40c8fd1e94f9c5ce`
- `Run frontend checks` - runs `python scripts/ci/run_disposable_checks.py --scope frontend --test-part ${{ matrix.part }}/3 --also ${{ matrix.also }} --timeout-seconds 900 --output /tmp/workchord-frontend-results`
- `Upload frontend results and durations` - uses `actions/upload-artifact@cf430e030ddbb5b0abf93d22962f4752f3646cd9`

### clients


### build

- `Require every check to finish successfully` - runs `python3 - <<'PYTHON' import json import os results = json.loads(os.environ["CHECK_RESULTS"]) inventory = {"changes", "docs", "packaging", "sqlite_shards", "postgresql_shards", "sqlite", "postgresql", "frontend", "clients"} if set(results) != inventory: raise SystemExit("Required check inventory differs") if results["changes"]["result"] != "success": raise SystemExit("The change scope could not be determined") docs_only = results["changes"]["outputs"].get("docs_only") == "true" required = {"docs"} if docs_only else {"packaging", "sqlite_shards", "postgresql_shards", "sqlite", "postgresql", "frontend", "clients"} skipped = inventory - {"changes"} - required failed = {name: results[name]["result"] for name in required if results[name]["result"] != "success"} if failed: raise SystemExit(f"Required checks did not succeed: {failed}") ran = {name: results[name]["result"] for name in skipped if results[name]["result"] != "skipped"} if ran: raise SystemExit(f"Checks outside this change scope did not skip: {ran}") scope = "documentation-only" if docs_only else "full" print(f"All required checks for a {scope} change completed successfully") PYTHON`

## Notes

Automatic PR/main CI runs dedicated SQLite/PostgreSQL scopes, a single frontend scope, packaging/contracts, and a reusable browser/Android workflow. Full backend and frontend workloads are not repeated inside browser jobs. Native PostgreSQL, pinned Python/Node versions and dependency caches remain in use. Static Compose configuration requires no image pulls; full deployment acceptance remains separately dispatched.

The final aggregate retains the Source and build checks status name and requires packaging, both database variants, frontend and the browser/Android workflow to succeed. Failed, cancelled, skipped or missing required dependency results cannot pass. Native runner jobs establish a deadline before setup, reserving three minutes for cleanup and artifact upload. Workflow definitions do not themselves establish hosted completion.

The packaging lane checks both the client schema export and the backend-derived Android examples before client delivery. Fixture freshness and runtime/device acceptance remain separate evidence boundaries.

The SQLite check command has a 1,200-second budget inside a 25-minute job. PostgreSQL has 1,500 seconds inside 30 minutes, and the frontend command has 900 seconds inside 20 minutes. The difference leaves time for setup, cleanup and artifact upload.
