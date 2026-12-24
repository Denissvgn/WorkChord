# Resuming deliveries through deployment

`workchord-iteration deliver` continues recorded deliveries after a restart, from publication to a verified deployment. One pass finds every delivery journal and release journal on the host, compares them with WorkChord, Git and the deployment target, and takes the coordinator steps that a recorded decision already authorizes. For every other step it names the owner and the action. A task stays in the list after it is accepted and closed, until its release is deployed.

The command runs without the desktop app, terminal or client that started the work. It never launches an agent, and it holds no worker or reviewer credential. It adds no permission: publishing, merging and each release stage still need their own recorded authorization.

## Configure a host

Install the WorkChord backend package, Git and an authenticated `gh`. Enroll a PM installation for this host as described in [Run an independent iteration coordinator](iteration-coordinator.md). Use a PM actor that no running `coordinate` host uses, because each pass takes over that actor's writer session.

Keep both profiles outside the checkout. They hold no credential, only the names of environment variables.

```toml
# instance.toml
base_url = "https://work.example.org"
secret_refs = { host_pm = "WORKCHORD_PM_INSTALLATION", operator = "WORKCHORD_OPERATOR_KEY" }
authorized_stages = ["plan", "merge", "deploy"]
requested_stages = ["plan", "merge", "deploy"]

[dispatch]
project_id = 4
iteration_id = 9
repository = "example/project"

[coordinator]
actor_id = 15
installation_id = "0123456789abcdef0123456789abcdef"
secret_ref = "host_pm"

[delivery]
runner_version = "1.14.2"
operator_secret_ref = "operator"
```

```toml
# host.toml
state_root = "/srv/workchord/state"
authorized_stages = ["plan", "merge", "deploy"]

[delivery]
remote = "origin"

[delivery.hooks]
release-hook = "hooks/release-hook"

[runtime.codex]
resume = "session"
argv = ["/srv/workchord/bin/codex-session-check"]

[runtime.claude-code]
resume = "queue"
```

- `runner_version` is the installed package version this delivery was qualified with. Another version stops the pass.
- `state_root` holds the journals in its `deliveries` directory. Relative hook paths start at the host profile's directory.
- Without `merge` in the stages, the pass reads merges back but issues none.
- Name a credential that hooks need in `secret_refs` too, so it is removed from their output.

Keep these files together in `<state_root>/deliveries`: the operation journals that `workchord-iteration run` writes, the reviewer journals that merge authorizations name, and `release-<release id>.json`, which the command creates. A task journal that a release plan names must be there before the pass starts.

## Run a pass

Read the current generation from `GET /api/agent/me/pm-harnesses`, then check the prerequisites. `--check` writes nothing.

```sh
workchord-iteration deliver --instance-profile "$instance" --host-profile "$host" \
  --repository-root "$checkout" --expected-generation "$generation" --check
workchord-iteration deliver --instance-profile "$instance" --host-profile "$host" \
  --repository-root "$checkout" --expected-generation "$generation" --plan plan.json --decision cut.json
```

A missing prerequisite stops the pass before its first write. The output lists each one with its owner. After that, the pass activates the host's PM installation, which is its first write, and prints the new `generation` for the next pass. Add `--handover` with the generation you observed to replace a writer that is still active, including this host's own earlier pass.

The command prints one JSON object. Exit 0 means every delivery is deployed or there is nothing to do. Exit 2 means that a prerequisite is missing or that `next_owner` has to act:

| `next_action` | What it means |
| --- | --- |
| `resume_session` | The worker's runtime can continue its original session |
| `requeue_for_new_attempt` | The runtime takes work only from its queue, its session is gone, the run ended, or the submitted work was returned. The PM authorizes a new attempt |
| `continue_newer_attempt` | A newer assignment carries the task. The worker of that assignment continues |
| `confirm_submit` | WorkChord already holds the submission. The same worker resumes the journal. Do not requeue the task |
| `hold` | This host has no adapter for the worker's runtime, or the task is postponed. `blocker` says which. Configure an adapter, or let the PM decide |
| `authorize_merge` | The reviewed merge has no recorded authorization |
| `review` | The reviewer has to finish the acceptance |
| `confirm_merge` | The merge is not confirmed at the provider yet. Run the pass again when the provider answers |
| `deliver_release` | The task is accepted, from this or another attempt. Its release plan, a decision or the deployment is outstanding |
| `authorize_<stage>` | The release approver has to record a decision for that stage |
| `reconcile`, `reconcile_and_resume` | The states disagree. `blocker` says what to check |

The task's state in WorkChord decides before a journal does. A journal of an earlier attempt can stay in the directory. The pass marks it `superseded`, or `withdrawn` for a canceled task, and never asks for a new attempt while the task is implemented or accepted. A postponed task, or one that was closed without an acceptance, waits for the PM.

Every pass reads each task again, also after its acceptance and deployment. If an accepted task was reopened, or a task is open although its submitted pull request is merged, the journal shows `reopened` and waits for the PM, unless a newer attempt already carries the task. The release holds before its next tag, provider release, hook or shipping. It continues when the task is accepted again with work that the release commit contains. If the new acceptance brought a merge that the release commit lacks, move the release journal out of the directory and start the release again with its `cut`. Use a new version and tag if the old tag already exists.

While the claim is live, the same worker actor can always resume its journal with `workchord-iteration resume`, on any host and without its original session. Another actor cannot use that claim. If the runner reports that the provider cannot enforce the authorized target revision, merge the pull request by hand. The next pass confirms the merge.

A `session` adapter is a program of your own that reads `{"kind", "session_id", "model"}` as JSON on its input and prints `{"resumable": true}` or `{"resumable": false}`. All knowledge of the runtime's sessions stays in that program.

## Plan a verified deployment

Write the release plan as described in [Closing out a release](iteration-release.md), with these differences. The plan then holds no path of a single host.

```json
"tasks": [{"task_id": 41, "journal": "41.json"}],
"deployment": {
  "environment": "shared",
  "acceptance_key": "<base64 of the 32-byte Ed25519 public key>",
  "pass_environment": ["DEPLOY_HOST"],
  "hooks": {
    "target": {"ref": "release-hook", "sha256": "<digest of the file>", "args": ["target"], "timeout_seconds": 60},
    "maintenance": {"ref": "release-hook", "sha256": "<digest of the file>", "args": ["backup"]},
    "deploy": {"ref": "release-hook", "sha256": "<digest of the file>", "args": ["deploy"]},
    "acceptance": {"ref": "release-hook", "sha256": "<digest of the file>", "args": ["accept"]}
  }
}
```

- A task `journal` is a file name in the `deliveries` directory.
- All four hooks are required. Each names a key of the host's `[delivery.hooks]` and the SHA-256 digest of the approved file. Another file is refused.
- `cleanup` names no `repository_root`, and worktrees cannot be listed. Remove them on the host that has them.

Hooks receive the variables listed in [Deployment hooks and evidence](iteration-release.md#deployment-hooks-and-evidence) and three more:

| Variable | Use |
| --- | --- |
| `WORKCHORD_RELEASE_DEPLOYMENT_ID` | Identifies this deployment attempt. Store it on the target |
| `WORKCHORD_RELEASE_FENCE` | `<PM actor>:<generation>` of the coordinator. Store the one you accepted last. Refuse a change from an older generation of the same actor, and any change from another actor |
| `WORKCHORD_RELEASE_PREVIOUS_COMMIT` | The commit the target ran before this attempt. Refuse the deployment if the target runs another |

Generations of two PM actors have no order, so a target cannot tell which of the two is newer. When another PM actor takes over deployments, first make sure that the earlier coordinator has stopped and no hook of it is running. Then have the target's operator clear the stored fence.

Every hook writes a JSON object to `WORKCHORD_RELEASE_EVIDENCE`.

**`target`** changes nothing. It reports what the target runs: `commit`, `version`, `idle`, `healthy`, `fence`, `deployment_id` and `backup`. Report `null` for `commit` and `version` only when nothing is deployed. Report `idle: false` while any change to the target is running, including one that an earlier hook started and left behind.

**`maintenance`** makes the backup and reads it back. It writes `commit`, `version`, `deployment_id` and `backup` with a `reference` such as `backup:2027-01-05`, its `sha256`, `"verified": true` and the same `deployment_id`. The target then reports the same backup.

**`deploy`** writes `commit`, `version` and `deployment_id`.

**`acceptance`** writes the same three fields, `"accepted": true` and `"healthy": true`. It signs the exact bytes of that file with the Ed25519 private key that belongs to `acceptance_key`, and writes the base64 signature beside it with `.sig` added to the name. It inspects the target and must not change it. It can run twice after an interruption.

With `maintenance_window_id` in the plan, that window must be in progress right before the `maintenance` and the `deploy` hook, on every pass and also before a repeat. If it ends after the backup, nothing is deployed. If it ends after the build was deployed, the pass can still run the `acceptance` hook, because that hook changes nothing and the build would otherwise stay unverified. A finished window cannot be started again, so a delivery that still needs its backup or deploy hook then needs a new window and a new release plan. Move the old release journal out of the directory before you start the new one.

The runner reads the target before the backup and after each hook. The journal keeps every reading, the backup, the build and backup to roll back to, the signed evidence and the digests. The release is marked shipped only when the target is healthy and idle on the released commit.

## What stops a delivery

- **The target cannot be read, or its answer is incomplete.** Its state is uncertain, so nothing runs. Restore the `target` hook. An unreadable target is never treated as an empty one.
- **The target is busy, or runs the release commit from an unknown deployment.** Have the operator reconcile the target.
- **A hook fails, a backup does not verify, the acceptance signature is wrong or the target is unhealthy.** The release stays unshipped. After you corrected the cause, record a deployment decision for the next attempt. The journal still names the build and backup from before the first attempt. The runner does not roll back by itself.
- **A hook was interrupted.** The next pass asks the target. If the target proves the effect, the pass adopts it and continues. If the target is unchanged and idle, the same host runs the hook once more. In every other case, check that the hook has ended on the host that started it, then record a decision for the next attempt.
- **A hook of an earlier pass is still running on this host.** Let it finish and run the pass again. The runner sees a hook process that it started and the children that keep its open files. It does not see a process that a hook detached or started with closed files, as Python does by default. After a timeout the runner ends only the hook itself. Such work must show in the target's `idle: false`.
- **The maintenance window is not in progress.** Begin it and run the pass again.

## One owner at a time

- **On one host,** a lock on each journal admits a single process.
- **Across hosts,** WorkChord admits one PM writer generation. The pass confirms it before every merge, tag, hook, server record and removal. A replaced coordinator stops with `writer_changed`. One that starts from an old generation stops with `check_existing_writer`.
- **In the journals,** each records the generation that last continued it. An older generation is refused as stale, and a journal of another PM actor is refused. `workchord-iteration release` refuses these journals.
- **On the target,** the fence and previous commit let the target refuse a late command. WorkChord cannot recall a hook that has already started, so implement both checks in the deploy hook.

## Move to another host

Stop the first host. Copy the whole `deliveries` directory, including the evidence directory, and configure the second host with its own installation, profiles and paths. Then run a pass with the generation you observed. Always copy the newest state: if the target shows a deployment that the journal does not record, the pass holds.

The runner writes no credential, claim token or host path into the journals. It removes known values from hook output: the credentials in `secret_refs`, the passed variables whose name marks a secret, and tokens in the form that WorkChord and GitHub issue. This is a safety net with limits. It does not find a value that is encoded or escaped, a value shorter than eight characters, or a secret that no profile or variable names. Hooks must not print secrets.

The log of an interrupted hook keeps what the hook printed until the next pass cleans it. Run a pass before you copy the directory, or leave the `.log` files out. The logs are readable only by the coordinator's account.

Existing release plans with `argv` hooks, and their journals, continue to work with `workchord-iteration release`. `deliver` refuses them and says why.
