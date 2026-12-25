# Closing out a release

`workchord-iteration release` takes a WorkChord release from its accepted tasks to a shipped release. Each stage runs only after a recorded decision authorizes it. The runner stops at the first stage without one and continues from there when the next decision is recorded. Every task must already be merged and accepted, as described in [Reviewing and accepting a delivered pull request](iteration-review.md).

To resume deliveries on another host, or to check the backup, the deployed build and its acceptance against the target itself, use [`workchord-iteration deliver`](iteration-deliver.md). It runs the same stages and decisions, and refuses plans with `argv` hooks.

Run the command in the coordinator's process with `WORKCHORD_BASE_URL`, `WORKCHORD_ADMIN_API_KEY` and an authenticated `gh`. Keep the release journal, plan and decisions in a coordinator-owned directory outside any checkout.

## Stages

| Stage | What the runner does | Decision names |
| --- | --- | --- |
| `cut` | Reads back the release, every required task, its merges and the final CI on the target | — |
| `docs` | Confirms the reviewed docs commit is on the protected target, contains the cut, changes nothing but the protected docs since the cut, and passed CI. Records the digest of each protected docs file | `commit` |
| `tag` | Creates the release tag at the release commit, or confirms the existing one | `commit` |
| `provider_release` | Publishes the provider release from the approved notes, or confirms the existing one | `commit` |
| `deployment` | Runs the configured maintenance, deploy and acceptance hooks | `commit`, `attempt` |
| `cleanup` | Removes the recorded resources of merged, closed tasks | — |

A stage that the plan does not configure is skipped. The release commit is the docs commit when the plan has protected docs, and otherwise the target head read at the cut. The docs commit is either the cut head itself or a later commit whose changes since the cut touch only the protected docs paths. If other code merged after the cut, start a new release journal so the cut reads it back.

The runner marks the WorkChord release shipped only after the stage named by `ship_at` completes. With `ship_at` set to `deployment`, that is after the acceptance hook confirms the deployed version. A failed deployment or acceptance leaves the release unshipped.

## The release plan

Write the plan once. The journal binds its digest, and every decision names that digest.

For this repository, the release coordinator [confirms wiki freshness](../local-development.md#confirm-the-wiki-on-main) against the latest merged source before starting the cut on `main` and records the full SHA checked. If the writer handoff is pending or the check fails, wait for the merge coordinator to complete the handoff and repeat the confirmation. Repeat the check if `main` advances before the cut. Refresh work stays in the [per-merge writer handoff](../local-development.md#refresh-after-a-main-merge).

```json
{
  "schema_version": 1, "instance": "https://workchord.example.com", "project_id": 9, "release_id": 10,
  "version": "1.12.0", "tag": "1.12.0", "repository": "example/project", "target": "main",
  "required_ci_checks": ["backend", "frontend"],
  "tasks": [
    {"task_id": 41, "journal": "/srv/coordinator/runs/41.json",
     "resources": [{"kind": "worktree", "path": "/srv/checkouts/41"},
                   {"kind": "local_branch", "name": "task-41"},
                   {"kind": "remote_branch", "name": "task-41"}]},
    {"task_id": 42}
  ],
  "closeout_tasks": [43, 44],
  "protected_docs": {"paths": ["docs/releases/1.12.0.md"]},
  "provider_release": {"name": "Project 1.12.0", "notes": "docs/releases/1.12.0.md"},
  "deployment": {
    "environment": "shared", "maintenance_window_id": 3, "pass_environment": ["DEPLOY_HOST"],
    "hooks": {"maintenance": {"argv": ["/srv/release/backup.sh"], "timeout_seconds": 900},
              "deploy": {"argv": ["/srv/release/deploy.sh"], "timeout_seconds": 3600},
              "acceptance": {"argv": ["/srv/release/accept.sh"], "timeout_seconds": 1800}}
  },
  "ship_at": "deployment",
  "cleanup": {"repository_root": "/srv/coordinator/project", "remote": "origin"}
}
```

- `tasks` are the required tasks. Each must be closed and accepted, with a merged pull request that WorkChord observed on the target. A task `journal` is optional. When it is given, its verified merge must match WorkChord's observation.
- `closeout_tasks` are release tasks that stay open during closeout, such as the release and deployment tasks. The release's task list must equal the required and closeout tasks.
- `provider_release.notes` must be one of the protected docs.
- `ship_at` is `tag`, `provider_release` or `deployment`, and that stage must be configured.

## Recording decisions

```json
{"authorized": true, "stage": "tag", "release_id": 10, "plan_sha256": "<plan digest from the journal>",
 "decided_by": "release owner", "reason": "Notes reviewed; tag the release", "commit": "<release commit>"}
```

Pass one or more decisions with `--decision`. The runner records each one in the journal and then continues.

When `docs` is configured, supply its decision first. The release coordinator withholds `tag` until the freshness confirmation covers the exact SHA recorded by the `docs` receipt, or the cut SHA if `docs` is skipped. If the check was missed at that SHA or failed transiently, run the read-only freshness check again from a clean checkout of that SHA. Only a pass there clears the hold.

If freshness requires a committed writer refresh, keep the old journal on hold. Once the writer merge lands, the coordinator starts a new journal and cuts at the revision covered by a passing freshness check.

```sh
workchord-iteration release --journal "$journal" --plan "$plan"
workchord-iteration release --journal "$journal" --decision cut.json
workchord-iteration release --journal "$journal" --decision docs.json
workchord-iteration release --journal "$journal" --decision tag.json
workchord-iteration release-status --journal "$journal"
```

The command exits with status 2 when it stops at an unauthorized stage or holds, and prints the next owner and action. `release-status` reads the journal without network access. A decision for a completed stage is refused.

The journal records the next owner and action for the cause of the latest stop. After a failed deployment attempt, that is the release approver. A call that is refused before it asks WorkChord creates no journal and changes none: the plan is unusable or names another instance, `WORKCHORD_BASE_URL` or `WORKCHORD_ADMIN_API_KEY` is not set, or a decision cannot be read or does not fit the plan. After such a first call, correct the plan or the decision and start again. The journal is written before the first request to WorkChord. It is bound to its plan from then on, and a changed plan is refused. Once a release is deployed and shipped, the command no longer reads the WorkChord release, so a later change of its status neither holds it nor ships it again. Only its cleanup can still run.

## Holds and recovery

- **Final CI fails or is pending on the target.** The cut holds. Fix the target and resume. The cut reads the new target head.
- **A task under `tasks` is not closed and accepted, or its merge is missing from the target.** The cut holds until WorkChord and the provider agree.
- **A provider command does not confirm.** Resume. The runner reads the tag or release back before it issues the command again, and issues it at most twice.
- **A deployment hook fails, times out or is interrupted.** The attempt fails and the release stays unshipped. Record a deployment decision for the next attempt number to run the hooks again.

## Deployment hooks and evidence

The hooks run in order: `maintenance` (optional), `deploy`, then `acceptance`. When the plan names `maintenance_window_id`, that WorkChord maintenance window must be in progress for this version before any hook runs. Without a window, the maintenance hook must enforce your own deployment rule, for example no running work on the server.

Each hook receives `WORKCHORD_RELEASE_ID`, `WORKCHORD_RELEASE_VERSION`, `WORKCHORD_RELEASE_TAG`, `WORKCHORD_RELEASE_COMMIT`, `WORKCHORD_RELEASE_ENVIRONMENT` and `WORKCHORD_RELEASE_EVIDENCE`. From the coordinator's own environment it receives only `PATH`, `HOME`, `LANG`, `LC_*`, `TMPDIR` and the names listed in `deployment.pass_environment`. Tokens and other credentials reach a hook only when the plan lists them, and the coordinator's WorkChord credentials never do. The `environment` name uses letters, digits, `.`, `_` and `-`.

The deploy and acceptance hooks write a JSON object to the evidence path with the deployed `commit` and `version`. The acceptance hook also writes `"accepted": true`. The runner keeps each evidence file read-only beside the journal and records its digest. Hook output goes to a log readable only by the coordinator's account. The time the acceptance hook finished becomes the release's `shipped_at`.

### Where the deployment is recorded

When WorkChord advertises the `release-deployments-v1` feature in `/auth/me`, the runner records the accepted deployment on the release after acceptance. It sends the environment, release commit, the time the deploy hook finished, `accepted`, and the digest of the acceptance evidence. The server returns the same event for a repeated submission, so a resume does not add another. The release is marked shipped only after this record is confirmed.

Without that feature, or without an `environment` in the plan, the evidence stays in the release journal and its evidence directory only. `release-status` reports this under `deployment_record`. Keep the journal directory as the deployment record in that case.

## Cleanup

Cleanup acts only on the resources the plan records for a required task. Nothing else in the repository is touched. At the cut, each resource is bound to the heads of its task's merged pull requests. A remote branch must be the task's published branch.

| Resource state | Result |
| --- | --- |
| Already gone | Recorded as absent |
| At a merged head, task closed, worktree clean and unlocked, branch not checked out | Removed |
| Task reopened, worktree with changes, untracked or ignored files, or locked, or branch checked out | Left in place; cleanup holds until the work ends |
| At a head that is not contained in the target, for example after a squash merge | Left in place |
| Moved to another commit | Left in place |

Ignored files such as `.env` or `.venv` keep a worktree in place, because removing the worktree would delete them. Set `"allow_ignored_files": true` under `cleanup` to remove such worktrees anyway. Branch names must be valid Git branch names, and the runner compares returned refs by their exact full name. Branches are deleted only while they still point at the recorded head. Each run records the inventory of its resources before and after. Repeating the command is safe: removed resources read as absent.
