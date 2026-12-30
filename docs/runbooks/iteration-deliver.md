# Resuming deliveries through deployment

`workchord-iteration deliver` continues recorded deliveries after a restart, from publication to a verified deployment. One pass reads the delivery and release journals in the host's `deliveries` directory, compares them with WorkChord, Git and the deployment target, and takes the coordinator steps that a recorded decision already authorizes. For a step that is not its own, it names the owner and the action. It also shows the tasks whose attempt ended with [saved work](#resume-saved-work), and requeues one when the PM has decided so. An accepted and closed task that has an operation journal on the host stays outstanding until its work is deployed.

The command runs without the desktop app, terminal or client that started the work. It launches no agent and uses no worker or reviewer credential. It adds no permission: a merge and each release stage still need their own recorded authorization.

## Configure a host

Install the WorkChord backend package, Git and an authenticated `gh`. Enroll a PM installation for this host as described in [Run an independent iteration coordinator](iteration-coordinator.md). Use a PM actor that no running `coordinate` host uses, because a pass takes over that actor's writer session.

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
- `deploy` must be in all three lists of stages, or the pass does not start. Without `merge` in one of them, the pass reads merges back but issues none. In both cases it names the owner of the profile that leaves the stage out.
- Name a credential that hooks need in `secret_refs` too, so it is removed from their output.

Keep these files together in `<state_root>/deliveries`: the operation journals that `workchord-iteration run` writes, the reviewer journals that merge authorizations name, and `release-<release id>.json`, which the command creates. A task journal that a release plan names must be there before the pass starts. Reviewer journals have to be there too: the operation journal records their path relative to itself, so another host finds them only when they move together.

A journal that belongs to another WorkChord instance, project or repository counts for nothing here. The pass names it for the operator, who moves it out. If such a release is not deployed yet, the pass does not start.

## Run a pass

Read the current generation from `GET /api/agent/me/pm-harnesses`, then check the prerequisites. `--check` writes nothing.

```sh
workchord-iteration deliver --instance-profile "$instance" --host-profile "$host" \
  --repository-root "$checkout" --expected-generation "$generation" --check
workchord-iteration deliver --instance-profile "$instance" --host-profile "$host" \
  --repository-root "$checkout" --expected-generation "$generation" --plan plan.json --decision cut.json
```

A missing prerequisite stops the whole pass before its first write, and the output names it with its owner. Problems on the host are listed together. WorkChord is asked only when the host has none. With everything in place, the pass activates the host's PM installation, which is its first write, and prints the new `generation` for the next pass. Add `--handover` with the generation you observed to replace a writer that is still active, including this host's own earlier pass.

The command prints one JSON object. Exit 0 means that nothing is outstanding for the journals on this host and that the recovery list, if the PM may read it, holds no task of the iteration that is not canceled. Exit 2 means that a prerequisite is missing, that the activation did not succeed, or that `next_owner` has to act:

| `next_action` | What it means |
| --- | --- |
| `resume_session` | The worker's runtime can continue its original session |
| `requeue_for_new_attempt` | The runtime takes work only from its queue, its session is gone, the run ended, or the submitted work was returned. The PM authorizes a new attempt |
| `continue_newer_attempt` | A newer assignment carries the task. The worker of that assignment continues |
| `confirm_submit` | WorkChord already holds the submission. The same worker resumes the journal. Do not requeue the task |
| `hold` | This host has no adapter for the worker's runtime, or the task is postponed. `blocker` says which. Configure an adapter, or let the PM decide |
| `authorize_merge` | The reviewed merge has no recorded authorization, or a profile leaves out the `merge` stage. `next_owner` can add it |
| `review` | The reviewer has to finish the acceptance |
| `confirm_merge` | The merge is not confirmed at the provider yet. Run the pass again when the provider answers |
| `deliver_release` | The task is accepted, from this or another attempt, but its work is not deployed yet. `blocker` says what is missing |
| `authorize_<stage>` | The release approver has to record a decision for that stage. After a failed attempt, `blocker` names the number of the next one |
| `reconcile`, `retry_readback` and any other action | The states disagree, or a read failed. `blocker` says what to check |

Owner and action describe what stopped this pass, not an earlier one. When the run of a journal still holds its claim, the entry for a new attempt has `retry_at` with the end of that claim. [Resume saved work](#resume-saved-work) lists the actions of entries under `retained`.

The task's state in WorkChord decides before a journal does. A journal of an earlier attempt can stay in the directory. While the task is implemented or accepted, the pass asks for no new attempt. It shows such a journal as `superseded`, or as `withdrawn` for a canceled task. A postponed task, or one that was closed without an acceptance, waits for the PM.

Every pass reads the task of each journal again, also after its acceptance and deployment. If an accepted task was reopened, or a task is open although its submitted pull request is merged, the pass shows `reopened` and names the PM, unless a newer attempt already carries the task. An unfinished release that lists the task under `tasks` holds before its next tag, provider release, hook or shipping. It does so also for a task without a journal here. A reopened task under `closeout_tasks` does not hold the release. The release continues when the task is accepted again with work that the release commit contains. If the task has a merge that the release commit lacks, [cut the release again](#withdraw-a-release-or-cut-it-again).

While the claim is live, the same worker actor can resume its journal with `workchord-iteration resume`, also on another host and without its original session. Another actor cannot use that claim. If the runner reports that the provider cannot enforce the authorized target revision, merge the pull request by hand. The next pass confirms the merge.

A `session` adapter is a program of your own that reads `{"kind", "session_id", "model"}` as JSON on its input and prints `{"resumable": true}` or `{"resumable": false}`. If it fails, takes longer than a minute or prints something else, the session counts as gone.

## Resume saved work

An attempt can end while its work is saved in a commit. Each pass also reads the recovery list of the project and iteration in the instance profile, and prints one entry under `retained` for each task there that is not canceled. With a decision of the PM, and with nothing else in the way, the pass requeues the task for the planned worker, gives the new assignment its routing assessment and execution preview, and names the worker as the next owner. It does not start the worker and does not publish. Publication needs its own authorization, as in the first attempt.

This needs more than a delivery does:

- The PM needs the scopes `recovery:read`, `recovery:write` and `planning:write`. Without `recovery:read`, the output has `recovery` with `state: not_read` in place of `retained`, and deliveries go on. The exit code can then be 0 although tasks wait. Without `planning:write`, no pass starts.
- `execute` has to be in the same three lists of stages as `deploy`. Without it, nothing is requeued, and deliveries go on.
- The host needs Git 2.38 or newer. With an older one, each task whose saved commit is read says `restore_checkout`, and nothing is requeued.
- The checkout has to contain the saved commit. The host profile needs a `[runtime.<kind>]` entry for the runtime of the new attempt.

While the PM may read the list, each task in it that is not canceled keeps the exit code at 2 until somebody has cleared it. That covers every such task of the iteration, also one that this host has no journal for.

### Prepare the attempt

1. When the worker stops, it commits its work and seals the attempt with a checkpoint that says `retained`. The seal lists the commit, or no commit.
2. The PM releases the ended attempt with `POST /api/agent/recovery/{task_id}/release`.
3. The PM records the remaining hours for the saved commit with `POST /api/agent/recovery/{task_id}/estimate`, kind `local_commit` and the 40-digit commit.
4. The PM records a routing assessment for the current task version.
5. Run a pass. If nothing else is open, the entry says `authorize_recovery` and prints a `proposal`.

### Decide

Save the `proposal` in a file and add `authorized`, `decided_by` and `reason`. Give the file with `--decision`, which can be repeated.

```json
{
  "authorized": true,
  "decided_by": "the PM",
  "reason": "Finish the saved work",
  "action": "workchord.recovery.requeue",
  "instance": "https://work.example.org",
  "project_id": 4,
  "task_id": 41,
  "task_version": 15,
  "run_id": 204,
  "commit": "0123456789abcdef0123456789abcdef01234567",
  "assessment_id": 123,
  "actor_id": 18,
  "model": "example.worker.high",
  "reviewer_profile_id": 48,
  "runtime": "codex",
  "checkout": "clean",
  "branch": "wc-41-guide",
  "pull_request": 7,
  "conflicts": []
}
```

- `runtime` is the kind that the new attempt is meant for. The PM can name another one than the ended attempt had. Fill it in when the ended run names none.
- `checkout` is `clean` when a worktree of the attempt's branch is on the commit here and has no changes. Otherwise it is `not_seen`: nobody has looked for changes of the attempt that were not committed. A detached worktree, or one of another branch, does not count as the attempt's. A pass does not see changes on another host.
- `branch` is the branch at the remote that the new attempt continues, and `pull_request` is its open draft. Each is `null` when there is none. Read `branch_note` beside the proposal before you approve: it says how the branch is known and names what is left alone. [Whose branch it is](#whose-branch-it-is) has the rule.
- `conflicts` lists the files in which the saved commit conflicts with the target. The new attempt settles them. The target is `base_branch` of the repository profile, or the default branch of the remote if the profile names none.
- `reason` is stored in WorkChord as written, behind one line that names the commit, the run and the branch.

A file that cannot be read, or that names another instance or project, stops the pass before its first write. When another value no longer fits, the task is not requeued, and the entry names the value or the check that has to pass first. A used decision can stay in the command: the pass finds the requeue that it made, does not repeat it, and shows how far the new attempt is. Remove the file when its entry under `retained` says `drop_decision`, when the entry has no action because the work was accepted, and before you give a new decision for the same task. Without the file, a pass does not show a resumed attempt that has no journal on this host.

### Whose branch it is

Several branches can end at the saved commit: the attempt's, a copy, or the branch of a task that builds on it. A pass moves none of them, but `run` later moves the branch that the decision names. So each pass finds out which one is the attempt's.

It asks the branches that WorkChord links to the task: its branch links, and the branch of each linked open pull request. Only when there is none, it asks the local branches that end at the commit. The target branch never counts. If none of these branches has a head or a pull request at the remote, `branch` is `null`, and the new attempt publishes a new branch.

- A branch is taken without a question when a branch link names it, it has the commit here or at the remote, and no other linked branch has the commit here or anything at the remote.
- Any other of them is taken only when it has the commit or a branch link, and nothing else can be the attempt's: no other linked branch, no other local branch that has the commit, and no other task of the project that links it or its pull request.
- Otherwise the entry says `reconcile_pull_request` and lists the branches with what is known of each.

The worker's branch link at the begin settles this for most attempts. Without one, check `branch_note`. If it says that only Git names the branch, approve only when you know that the branch is the attempt's. If a published branch shall be continued and the proposal says `branch: null`, link that branch before you decide. After the requeue, `run` does not move it.

Uncommitted changes and newer commits follow the same question. Those of other branches do not hold the task while a linked branch has the commit, and `branch_note` names them. For uncommitted changes, the linked branch has to have the commit here. Newer commits of the linked branch itself hold.

Without a linked branch that has the commit, uncommitted changes in every worktree on the commit hold, because nobody can tell whose they are. Newer commits on a local branch then hold only when no local branch ends at the commit. While one still does, the branch with the newer commits does not hold, `branch_note` names it, and the pass neither looks it up at the remote nor sees uncommitted files in its worktree. If it is the attempt's branch, link it before you decide. A detached worktree with changes on the commit always holds.

To clear such an entry:

1. Unlink from the task each branch and pull request that is not the attempt's, and link the attempt's branch, for example with `POST /api/tasks/{task_id}/external-links/github` and the address of the branch. A name with `#`, `?` or percent codes is not linked as written, so give such a branch another name.
2. If the linked branch does not have the commit here, create it or move it there: `git branch <name> <commit>`, or `git branch -f` for one that is not checked out.
3. Record a routing assessment for the new task version, and run a pass.

You can add a link that you removed again when the new attempt has submitted its work, before you assign the review. Between the requeue and the submission a new link stops the attempt, during the review it makes the review stale, and after the acceptance it makes the acceptance stale.

These cases stay with the PM:

- A branch that is only at the remote, without a link and without a local branch here, is not seen. The new attempt can then open a second draft.
- WorkChord knows another task as the owner only when that task belongs to the same project and has a link.
- A link is what a worker or the PM reported. A wrong branch link is followed when the attempt's own branch has no branch link, or when it is linked but this host does not have it and it is not at the remote. `branch_note` names it.
- A linked branch that ends before the commit is continued when nothing else can be the attempt's. `branch_note` says that it ends before the commit.
- A link that another task gets after the pass has read the tasks is not seen.
- Commits on a detached worktree after the saved commit are not seen.

### What a pass does with a decision

Before a requeue, a pass reads everything about the task twice. If both readings agree and the host is still the PM's writer, it sends the requeue. Then it records the assessment that the decision names for the new task version, with unchanged values, and asks for one execution preview. The carried assessment names the delivering PM as its assessor. Each requeue in a pass costs these three writes and two full readings of its task. An entry without a decision costs one reading at most.

If an answer is lost, run the pass again with the same file. It reads what WorkChord recorded and sends only what is missing. This also works on another host that has the decision, its own profiles and the commit. The pass stops asking when WorkChord has recorded three previews without the worker as eligible. After that, the PM reads the blockers and asks for one by hand. A request that WorkChord refuses records nothing, so each further pass sends it once until it is accepted. A missing or refused preview does not stop the worker from beginning.

If WorkChord refuses the requeue because the task's state changed, the decision stays usable while its values still fit, and the next pass then sends it again. A refusal with `agent_state_conflict` can have a cause that no entry names. If it comes back in each pass, the PM reads the task in WorkChord and removes the file from the command.

### Publish the new attempt

The worker begins its assignment and publishes with `workchord-iteration run`. For an attempt that a pass requeued, the journal records `resumed_from` with the run, the commit and the `branch` of the decision. For such an attempt:

- The candidate has to contain the saved commit. Merge a newer target into it. A new start, a squash or a rebase holds before the push.
- If the decision named a branch, publish from that branch. `run` moves it forward from the saved commit, or from an earlier commit of it, and keeps its open draft. It does not force the push. Any other remote head than these and the candidate holds, and so does `run` from another branch.
- If the decision named none, publish from the attempt's own branch. `run` moves no branch that is already at the remote. If the branch of your publication authorization is there and ends at the candidate, `run` uses it with its draft, as for every other assignment.
- To start fresh instead, end the run and let the PM requeue the task by hand. Then `run` checks neither the commit nor the branch of the ended attempt.
- Seal the new attempt too if it stops early. If it ends without a seal, the old commit is not offered again.

`run` needs the requeue record of every assignment of class `recovery`. An assignment of that class that the PM made with `POST /api/agent/assignments` has none, so `run` holds before the push. To publish its work, the worker seals the attempt, and the PM releases it, records the estimate and an assessment, and requeues the task with `POST /api/agent/recovery/{task_id}/requeue`. The worker then begins the new assignment and publishes with `run`.

These checks belong to `run`. A worker that pushes or submits in another way, and `workchord-iteration publish`, are not checked.

### Entries that wait

The entry names the owner and the reason. `retry_when` says when the next pass can give another answer. `retry_at` has a time only when one is known.

An entry under `retained` can also set the owner, action, reason and retry of an entry under `deliveries`:

- While the task is in the recovery list, every journal of the task that the pass could judge shows the step of the task's entry under `retained`.
- When the task is no longer in the list, the entry under `retained` says what became of a used decision. It then sets only the step of a journal that is shown as `superseded`, and never with `drop_decision`.
- Every other journal keeps its own step, as in a pass without the decision file. So the journal of the new attempt can name another role than the entry under `retained`: the first says what its delivery needs next, the second how far the attempt is. Both are right. After the review, for example, the journal says `authorize_merge` until the merge is authorized, and the entry under `retained` says `complete_acceptance`.

| `next_action` | Who clears it, and how |
| --- | --- |
| `authorize_recovery` | The PM records the decision, or a new one with the values of the `proposal` |
| `begin_attempt` | The worker of the new assignment begins |
| `release_attempt` | The PM releases the attempt. No saved work is proven before that. When the entry names an assignment, that assignment can no longer begin, and after its release the saved work waits again |
| `requeue_by_hand` | The PM requeues the task in WorkChord. `blocker` says why the saved commit cannot be continued with `run`: the task has no live owner and no sealed output, it is implemented while a run or an assignment of it still lives, the estimate names no commit, or the commit is already delivered. Delivered work is submitted by the new attempt without `run` |
| `review_saved_work` | The PM records the estimate again, for a commit that the seal lists if it lists any |
| `refresh_assessment` | The PM assesses the current task version |
| `review_routing_preview` | The named owner removes the blockers. The next pass asks again. After three previews the PM asks for the next one by hand |
| `restore_checkout` | The host owner makes the repository readable, or installs Git 2.38 or newer |
| `restore_commit` | The host owner fetches the commit from the worker's checkout, or runs the pass on the host that has it |
| `settle_changes` | The PM has the attempt's changes in the worktree on that commit discarded, or saved on another branch. If they are somebody else's, the PM links the attempt's branch, which has to have the commit here. A detached worktree of somebody else gets a branch of its own |
| `settle_branch` | The PM has the attempt's newer commits moved to another branch, or requeues the task by hand to go on from them. If they are somebody else's, the PM unlinks that branch and its pull request, or links the attempt's branch |
| `reconcile_pull_request` | The PM links the attempt's branch and unlinks what is not the attempt's, as in [Whose branch it is](#whose-branch-it-is). If the attempt's own remote branch or pull request cannot be used, because it is closed, merged, ready for review, from another repository, into another branch than the target or of another line, the PM has the branch renamed, links the new name, and tells the worker |
| `wait_prerequisite` | The owner of the named prerequisite finishes it |
| `wait_start` | Nobody. The assignment can begin at `retry_at` |
| `read_work_decision` | The worker reads its own work decision, which names the cause |
| `resolve_task_blockers` | The PM removes the block, or the start date is still ahead |
| `configure_runtime` | The operator adds the runtime to the host profile, or the PM names another one in a new decision |
| `authorize_execute` | The named profile owner adds the `execute` stage |
| `restore_recovery_access` | The operator restores the named scopes of the PM |
| `resolve_refusal` | The PM removes the cause that the status and code name |
| `finish_verification` | The PM lets the verification end, or cancels it |
| `follow_rework` | The named owner clears the reasons that hold the rejected work |
| `drop_decision` | The PM removes the file from the command. The task waits for no recovery, or it does not exist |
| `continue_newer_attempt`, `review` | The new attempt runs, or waits for its review |
| `complete_acceptance` | The work passed its review. The coordinator has the pull request merged, and the reviewer then closes the task from its approval |
| `reconcile_and_resume` | Another host took over the writer session during the pass, and nothing was sent for this task. Continue there, or run a pass with the new generation |
| `retry_readback`, `check_access`, `reconcile` | A read failed or an answer was lost, the PM lost its access, or records disagree. `blocker` says which. If the tasks of the project cannot be read, a branch link of the attempt's branch ends it too, when that branch has the commit |
| any other action | A check that `coordinate` makes before it gives out work did not pass. See [Run an independent iteration coordinator](iteration-coordinator.md) |

The checks ask whether the PM, the planned worker and the reviewer are available. Work of the other team members does not hold a recovery. The reviewer is not reserved. Prerequisites are judged by what the operator may see, so one that the worker may not read can still stop the begin. A recovery keeps the reviewer profile of the first assignment.

## When a task counts as deployed

A pass follows the tasks that have an operation journal on this host, and shows no others. Every pass works this out again from the journals on the host, WorkChord and GitHub. It does not ask the target. A task is shown as `deployed` only when all of this is true:

- It is accepted, and at least one merged pull request into the release's repository and target is known for it. WorkChord links the pull request, or a journal on the host recorded the merge.
- One finished release holds all of these merges. A release is finished when its deployment was accepted and this delivery marked it shipped.
- A release plan on the host lists the task, in `tasks` or `closeout_tasks`.
- That release was shipped after the task's latest acceptance. If the task was accepted again after a release that lists it had shipped, the later release has to list the task too.

An accepted task that does not meet this stays at `deliver_release`, and `blocker` gives the reason:

- **No release plan lists the task.** List it in the plan of the next release, and in the WorkChord release. This is needed even when a finished release already contains the merge.
- **The task was accepted again after its release shipped.** Its new work, or its new acceptance, needs a later release that lists the task.
- **No merged pull request is known.** Link the pull request in WorkChord and refresh it, then deliver the task with a release that lists it.

A linked pull request of another repository or branch does not count here, and the entry names it in `pull_requests_not_counted`. An unfinished release that lists the task under `tasks` still holds for it, as [described below](#what-stops-a-delivery).

A finished release is history. The pass no longer reads the WorkChord release, so later changes to its status, version or task list neither hold it nor ship it again. Supplying a changed plan for it is refused. Only its cleanup can still be outstanding. That cleanup does not make its tasks outstanding. It leaves the resources of a reopened task in place and goes on when the task is accepted again.

A task that is reopened after its deployment is active work again. If it has a journal here, it stays outstanding until it is accepted again and a later release that lists it is finished. If it is canceled after its deployment, the pass shows it as `withdrawn`, and it needs no delivery.

A finished release does not follow a task that has no journal here. If such a task is reopened, canceled or accepted again, no pass reports it. Look at the task in WorkChord for its state. Work that it needs again is delivered by a later release. That release holds while the task is not accepted only if its plan lists the task under `tasks`.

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

With `maintenance_window_id` in the plan, that window must be in progress right before the `maintenance` and the `deploy` hook, on every pass and also before a repeat. If it ends after the backup, nothing is deployed. If it ends after the build was deployed, the pass can still run the `acceptance` hook, because that hook changes nothing and the build would otherwise stay unverified. A finished window cannot be started again, so a delivery that still needs its backup or deploy hook then needs a new window and a new release plan. [Withdraw the old release](#withdraw-a-release-or-cut-it-again) before you start the new one.

The runner reads the target before the backup, when it resumes, and after each hook that it runs. The journal keeps these readings, the backup, the build and backup to roll back to, and the digests of the evidence. The signed evidence is beside it. With `"ship_at": "deployment"`, the release is marked shipped only when the target is healthy and idle on the released commit.

## What stops a delivery

- **The target cannot be read, or its answer is incomplete.** Its state is uncertain, so nothing runs. Restore the `target` hook. An unreadable target is never treated as an empty one.
- **The target is busy.** Run the pass again when its work has ended.
- **The target already runs the release commit from another deployment.** If another release delivered the same commit, this release has nothing to deploy. Withdraw it. Land a new commit on the target branch, for example the release notes, and cut the release again. If no release explains the build, have the operator reconcile the target.
- **The target runs a newer build that contains the release commit.** The older release is never deployed over it. Withdraw the older release. If GitHub does not know the target's commit, the target's state is uncertain and nothing runs.
- **The release was canceled in WorkChord.** Nothing more is tagged, published, deployed or shipped. The PM reopens the release or withdraws it.
- **WorkChord shows the release as shipped, but this delivery did not ship it.** A GitHub webhook does this when the GitHub release is published, which can be before the deployment. If another host has a newer copy of this journal and finished the delivery there, use that copy. Otherwise the PM sets the release back to `building` in WorkChord. The next pass runs the steps that are already authorized, once, and then marks the release shipped. GitHub's repeated delivery of the same event does not ship it again.
- **A task under `tasks` has a merged pull request that WorkChord did not observe on the release target.** `blocker` names it. If its last read failed or is incomplete, refresh the link in WorkChord. If it belongs to another repository or branch, the PM removes its link from the task. That ends the task's acceptance, so the acceptance has to be recorded again for the closed task. The API routes are `POST /api/external-links/{link_id}/refresh-github`, `DELETE /api/external-links/{link_id}` and `POST /api/tasks/{task_id}/acceptance`.
- **An approved hook file was changed or is missing on the host, or a passed variable is not set.** While a release is not deployed, this is a missing prerequisite, so the whole pass stops, also for unrelated deliveries. Restore the approved file or the variable. If the file itself needs a correction, a decision for the next attempt does not help, because the plan names the old digest. [Withdraw the release](#withdraw-a-release-or-cut-it-again) without another pass and cut it again with a plan that names the new one.
- **A person set the release back after this delivery shipped it,** and its deployment is not finished. It is not shipped a second time. The PM marks it as shipped again or withdraws it.
- **A hook fails, a backup does not verify, the acceptance signature is wrong or the target is unhealthy.** The release is not marked shipped, unless `ship_at` names an earlier stage. If the cause was outside the hook files, correct it and record a deployment decision for the next attempt. The journal still names the build and backup from before the first attempt. The runner does not roll back by itself.
- **A hook was interrupted.** The next pass asks the target. If the target proves the effect, the pass adopts it and continues. If the target is unchanged and idle, the same host runs the hook once more. In every other case, check that the hook has ended on the host that started it, then record a decision for the next attempt.
- **A hook is still running on this host,** from an earlier pass or from another release for the same project and environment. Let it finish and run the pass again. The runner sees a hook process that it started and the children that keep its open files. It does not see a process that a hook detached or started with closed files, as Python does by default. After a timeout the runner ends only the hook itself. Such work must show in the target's `idle: false`.
- **The maintenance window is not in progress.** Begin it and run the pass again.

A deployment that was accepted is still recorded in WorkChord when its task was reopened or its release was canceled in the meantime, because the record states what happened. The release then holds before it is shipped, unless the reopened task is only under `closeout_tasks`.

## Withdraw a release or cut it again

Withdraw a release that was canceled, replaced or never deployed. Its journal would otherwise hold on every pass. Cut a release again when a task under `tasks` has a merge that the release commit lacks.

1. Make sure that no hook of the release is still running. If the prerequisites are met, run one more pass, so that the output of an interrupted hook is cleaned. If the hook files or variables are missing, that pass cannot run. The evidence directory can then hold a credential that a hook printed, so keep it private.
2. Create a directory outside `deliveries`. Move `release-<release id>.json` there, and `release-<release id>.json.evidence` if it exists. Keep both: they are the record of what was done. Leave the task journals and the `.hooks.lock` files where they are.
3. To cut the release again, the WorkChord release has to be `planned` or `building`. If it is already `shipped`, for example with `"ship_at": "tag"`, the PM sets it back to `building`. If the old tag already exists, set a new version on it. Write a plan with that version and a new tag. If the target already runs the release commit, land a new commit first. Run a pass with `--plan` and the `cut` decision, then record the other decisions. The attempts start at 1 again.

After a withdrawal, a task that has a journal here and that only the withdrawn plan listed waits until another plan lists it. Set the WorkChord release to `canceled` if that has not happened yet.

A journal that stays in `deliveries` under another name ending in `.json` still counts. Two journals of the same release stop the pass.

## One owner at a time

- **On one host,** a lock on each journal admits a single process, and one lock for each project and deployment environment admits the hooks of a single release.
- **Across hosts,** WorkChord admits one PM writer generation. The pass confirms it before every merge, tag, hook, server record and removal. A replaced coordinator stops with `writer_changed`. One that starts from an old generation stops with `check_existing_writer`.
- **In the journals,** each records the generation that last continued it. An older generation is refused as stale, and a journal of another PM actor is refused. `workchord-iteration release` refuses these journals.
- **On the target,** the fence and previous commit let the target refuse a late command. WorkChord cannot recall a hook that has already started, so implement both checks in the deploy hook.

## Move to another host

Stop the first host. Copy the whole `deliveries` directory, including the evidence directory, and configure the second host with its own installation, profiles and paths. Then run a pass with the generation you observed. Always copy the newest state: if the target shows a deployment that the journal does not record, the pass holds.

A pass writes no credential or claim token into the journals. The commands' own texts in the task journals, and in the journals of these releases, name no file or directory of the host outside `deliveries`. A saved reason says what the file is for, for example the submission packet or the journal of task 41, and what is wrong with it. It gives the file's name only when the file lies directly in `deliveries` or in the evidence directory of a release there. If the operating system, Git or an HTTP client reports an error, the journal keeps only its kind and facts such as the error code, the exit code, the HTTP status and the route. A program other than `git` and `gh` is saved as "a command". A route, an address, a branch or a path in the repository is saved whole.

The message of a refused command can show the full path of a file on its host, and so can the output of `deliver` for a release. For a task, `workchord-iteration status` and the `blocker` in the output of `deliver` can repeat the saved reason instead. A reviewer journal that is kept outside `deliveries` is recorded with its relative path.

What a person or a hook wrote is kept as it is: the plan, the decisions, the title, text and evidence of a submission, the reference of a backup and what the target reports. Put no host path into them.

The pass removes known values from hook output: the credentials in `secret_refs`, the passed variables whose name marks a secret, and tokens in the form that WorkChord and GitHub issue. This is a safety net with limits. It does not find a value that is encoded or escaped, a value shorter than eight characters, or a secret that no profile or variable names. Hooks must not print secrets.

The log and the evidence file of an interrupted hook keep what the hook wrote until the next pass cleans them. The pass that continues the release does this first. It does not when a hook is still running or when a prerequisite is missing. Run a pass before you copy the directory, and keep the files private until then. The logs are readable only by the coordinator's account.

## Releases with argv hooks

Release plans with `argv` hooks, and their journals, continue to work with `workchord-iteration release`. `deliver` refuses them: such a journal in the `deliveries` directory, finished or not, is a missing prerequisite, so the whole pass stops before it writes anything. The operator moves the release journal, and only that file, out of the directory and continues it with `workchord-iteration release --journal`, from the same working directory as before. Its evidence directory stays where it is, because the journal records the evidence with that path. Such a journal names full paths and belongs to its host.

`deliver` has no proof of what such a release deployed. Its tasks stay at `deliver_release`, because no release plan on the host lists them. When the release is finished, move their task journals out of the directory too. Before that, leave them in place if the plan names them.
