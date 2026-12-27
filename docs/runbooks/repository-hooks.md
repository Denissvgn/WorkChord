# Running repository hooks

Use `workchord-iteration run-hooks` to run repeatable project commands against an exact commit. Give parallel candidates on one POSIX host the same operator-owned host profile and state directory on a filesystem that supports `flock`. Run reviewed commands in a disposable account with access to the candidate and its scratch storage. Native commands inherit the account's filesystem permissions. Keep role credentials outside that account and mount any trusted CI store read-only.

Commit the hook declarations in `.workchord/repository.toml`. For example, a project with a schema checker could use this profile.

```toml
remote = "origin"
remote_url = "https://github.com/example/project.git"
base_branch = "trunk"
authorized_stages = ["verify"]

[hooks.schema]
workdir = "backend"
argv = ["python", "tools/check_schema.py", "--check"]
inputs = ["backend/tools/check_schema.py", "backend/schema.json"]
lockfiles = ["backend/requirements.lock"]
timeout_seconds = 120
receipt = "schema"
reuse = true
```

`workdir`, inputs and lockfiles are relative to the repository root. List exact regular files. An empty lockfile list is valid for a command with no dependency lock. The runner passes each argument literally. Native commands select their executable by the first argument's name in the host's `tools` table. The runner gives each command a fresh home, temporary directory and a minimal environment.

Keep the host TOML file outside the repository. The following values illustrate a host with two available slots. Set paths and capacity to the values for the actual host.

```toml
authorized_stages = ["verify"]
target_url = "https://github.com/example/project.git"
target_branch = "trunk"
state_root = "/srv/hooks/state"
evidence_root = "/srv/hooks/evidence"
max_jobs = 2
queue_timeout_seconds = 600

[tools]
python = "/opt/project/.venv/bin/python"

[toolchain_probes]
python = ["--version"]

[toolchain_files]
python = ["/opt/project/runtime-manifest.lock"]
```

```sh
workchord-iteration run-hooks --repository "$checkout" --host-profile "$host_profile" \
  --head "$candidate_commit" --base-head "$authorized_target_commit" --hook schema
```

Omit `--hook` to run the whole profile. The CLI checks the clean committed candidate, its ancestry, and the actual target ref at the approved local path or HTTPS URL. It verifies the target again before accepting a result. Each read-only command runs in a fresh detached checkout. The state directory coordinates the slot budget across CLI processes. Exit code 2 and the per-hook results identify failed or held work.

## Shared writes and ordering

Set `writer = "wiki"` on every hook that updates the same generated wiki. The value names both a host-wide lock and the persistent checkout under `state_root/checkouts/`. A writer's receipt includes the changed paths and a tracked binary patch. Generated files stay in that checkout. Reconcile dirty output there, then freeze the resulting commit before scheduling readers that consume it.

Use `after = ["schema"]` for prerequisites within a candidate. For a migration or final integration rehearsal, declare a writer and set `ordered = true`. Under `[stack_order]` in the host profile, give that hook's name an ordered array of full candidate commit IDs. A successor waits for its predecessor's verified completion record. Other hooks can use the available slots while it waits. Keep the same stack declaration across its candidates. Actual merges and publication use their separately authorized entry points.

On timeout or loss of the scheduling CLI, the supervisor terminates the hook process group. Use commands whose effects can safely be repeated and whose subprocesses stay in that group. Reinvoke the command to reconcile an interrupted attempt and retry. A dirty shared checkout requires operator reconciliation. Every new execution gets its own attempt directory under the configured receipt location.

## Reusing evidence

Opt a reader into `reuse = true` only when its declared inputs and provisioned runtime fully determine its result. Include external runtime dependencies in the host's toolchain file list or use an immutable image. The runner verifies the receipt and artifact hashes and binds the commit, tree, target, exact hook declaration, file bytes, runtime executable and probe, runner implementation and prerequisite receipts. A different commit requires a new run, including when the tree is identical.

For a Docker hook, set `image` to an alias in the repository hook. Configure `tools.docker`, `toolchain_probes.docker`, and a host table `[images.<alias>]` with the immutable local `id` and `platform`. The runner inspects the installed image before execution, mounts the checkout, and uses the declared command as its entry point. It uses the configured platform and image ID with pulling and container networking disabled.

For WorkChord CI qualification, use `ci-contract --target-repository OWNER/REPO --target-branch BRANCH --remote REMOTE` with the exact `--head`, `--base`, and `--repository-root` before allocating component runners. This reads the target through the coordinator's GitHub CLI. Issue the selected components on their required runners and assemble them with the installed `workchord-iteration ci-export`.

Set `require_ci_export = true` in the host or repository profile to require that qualification when running hooks. Supply `--ci-receipt FILE` and configure the host's `[qualification]` with the trusted store's absolute `root`, `instance`, `repository`, `project` and `project_id`. The runner checks the export against the exact candidate and verifies its component commands, revisions and artifact bytes before binding it to any hook result.

To let an expensive hook start only after an independent reviewer looked at the candidate, or the PM decided to go on without that, list it in `require_advisory` and pass `--advisory FILE`. See [Asking for an advisory before qualification](iteration-advisory.md).
