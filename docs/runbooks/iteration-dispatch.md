# Dispatching an iteration

Run `workchord-iteration dispatch` on the host that supervises the workers. Each invocation reads WorkChord and the host's slot inventory, then writes the current reservations to the host state directory. A reservation identifies the worker, assignment, queue revision, model, physical slot and source commit. The host uses the handoff ID with `dispatch --consume` to recheck the reservation and begin as the assigned worker. Keep the slot allocated in the host supervisor while starting the runtime. Reconcile on queue, capacity, review or runtime changes. Launch the worker after consumption returns its live begin receipt.

Authorize the `execute` stage in the repository, instance and host profiles. In `.workchord/repository.toml`, set the configured GitHub remote, its exact URL and the intended base branch. Keep the instance and host profiles outside the checkout. All coordinators using the same physical slots must share one host state directory.

The instance profile selects the iteration and its registered workers. Give each worker its own credential reference. The coordinator reader uses its separate admin credential for project, roster, capacity and dependency reads.

```toml
base_url = "https://workchord.example"
authorized_stages = ["execute"]
requested_stages = ["execute"]
secret_refs = { reader = "WC_COORDINATOR_READ_KEY", worker_a = "WC_WORKER_A_KEY" }

[dispatch]
project_id = 1
iteration_id = 2
repository = "example/project"
reader_secret_ref = "reader"
allow_early_start = true

[[dispatch.workers]]
actor_id = 3
secret_ref = "worker_a"
slot = "build-a"
catalog_key = "registered.gpt"
model_alias = "gpt-example"
```

Use the actual catalog key and configured model alias from the worker's enabled binding. Set `allow_early_start` to authorize work before its forecast date. WorkChord selects the assignment in queue order. An explicit earliest start, assignment not-before time, delivery hold or occupied capacity row still holds that assignment.

Configure an executable in the host profile that reads the supervisor's current physical slots across projects. The runner invokes its argument array from the host profile's directory. Map every worker sharing a physical slot to the same slot ID.

```toml
authorized_stages = ["execute"]
state_root = "/srv/workchord/dispatch-state"

[dispatch]
slots_argv = ["/opt/host/bin/runtime-inventory", "--json"]
```

The inventory returns one record per physical slot. Its state is `free`, `busy`, `paused` or `unavailable`. Report the catalog key, model alias and actor IDs supported by that slot.

```json
{"slots":[{"id":"build-a","state":"free","actor_ids":[3],"catalog_key":"registered.gpt","model_alias":"gpt-example"}]}
```

```sh
workchord-iteration dispatch --repository-root "$checkout" \
  --instance-profile "$instance_profile" --host-profile "$host_profile"
```

Read `lanes` in the JSON result for each actor's server decision, host state and reason. `reservation_count` is the number of current handoffs for this iteration. `state_root/dispatch.json` retains previous mappings and reservations from other scopes. Refresh the owning scope when its reservation clears. If the server reports a stale queued assignment, the PM can use the `reissue` record to cancel the old assignment and reissue its worker, reviewer, queue rank and hold on the current task version. Model-bound work requires a fresh routing preview. An open maintenance window holds new reservations. For an enforced-model assignment, dispatch reads the selected binding and its catalog revision, then matches them to the assignment snapshot and the model reported by the host slot.

Consume a reservation on the same host using the issued ID. Keep stdout private to the worker because the response includes its claim fence.

```sh
workchord-iteration dispatch --repository-root "$checkout" \
  --instance-profile "$instance_profile" --host-profile "$host_profile" \
  --consume "$handoff_id"
```

If the begin response is lost, retry with the same handoff ID and profiles. The journal keeps the original slot, worker and begin body through a restart, even when inventory reports `free` and `reservation_count` is zero. WorkChord checks the idempotency key and live claim on replay. The supervisor must treat repeat receipts for the same run as one handoff.

If consumption returns a hold, inspect the lane and its recorded run ID. The original worker reconciles a stale fence or withheld launch. Refresh the owning scope after reconciliation. Dispatch can release the slot when it confirms a begin refusal, a terminal run or the terminal assignment of an unresolved attempt, and the host reports the original slot free.

## Check the proposed reviewer before issuing work

For a planned task or released recovery, the supervisor uses the project
PM configured in `routing_reader.secret_ref`. The selection read uses the
current task version, assessment and exact proposal. Supply the actual
identifiers from the task and the project roster.

```sh
workchord-iteration reviewer-check --instance-profile "$INSTANCE" \
  --task-id "$TASK" --expected-task-version "$VERSION" --assessment-id "$ASSESSMENT" \
  --executor-actor-id "$WORKER" --executor-binding-id "$WORKER_BINDING" \
  --reviewer-profile-id "$REVIEWER_PROFILE" --reviewer-binding-id "$REVIEWER_BINDING"
```

Record the returned `fingerprint` at selection. Run the same command with
`--confirm "$FINGERPRINT"` immediately before the assignment or recovery
requeue. On a nonzero exit, stop before issuing work. Show the blocker codes,
responsible role and next step. Refresh the assessment separately when it is
missing or stale. A changed proposal requires a new selection. The check is
read-only and has no authority to alter credentials, permissions or skills.

The command compares a snapshot of the server's checks. Keep the usual
task-version, quota, schedule, assignment and begin requirements in place.
After submission, run the formal verification preview and independent review
on the actual candidate, including all contributors and publisher restrictions.

## Requiring merged prerequisites

When the iteration sets `require_merged_prerequisites`, dispatch uses the server's prerequisite decision for every ordinary and delivery prerequisite. A task starts only when each code prerequisite is independently accepted and its submitted pull request is verified as merged by the provider into the iteration repository and this checkout's base branch. Dispatch then reads the current base head and confirms that it contains every merge commit. The reservation records that head and the merges as its source, so the worker starts from the target branch itself.

To refuse starts on a server that cannot report this decision, add `require_merged_prerequisites = true` to the `[dispatch]` table. If the server does not report the policy as enabled for the iteration, a lane with prerequisites holds with `merge_prerequisite_decision_unavailable` and the PM as owner. Lanes without prerequisites are unaffected.

A held lane shows the reason, the server's `delivery_holds` and `next_owner`. Dispatch reasons include `prerequisite_merge_wrong_branch` (merged to a branch other than this checkout's base), `prerequisite_merge_not_in_target` (the current base head lacks a recorded merge), `prerequisite_repository_mismatch` and `prerequisite_evidence_changed`. Server reasons such as `prerequisite_acceptance_required` and `provider_merge_not_confirmed` pass through unchanged.

Under this policy a stack approval is a preparation artifact only. The lane reports `stack_approval = "preparation_only"`, and the approval never selects the source or authorizes a start.

Dispatch rechecks the decision before issuing a reservation, before and after the worker's atomic begin, and when it observes a resumed run. Each recheck also confirms that the live base still contains the recorded merges and the reservation's base head, so a rewritten target holds with `prerequisite_merge_not_in_target`. A changed prerequisite withdraws an unused reservation.

To carry the check into publication, copy the lane's `source.prerequisite_merges` into the publication authorization as `prerequisite_merges`. Before push, PR creation and submit, the supervisor then reads the prerequisite decision with the coordinator credential (`WORKCHORD_BASE_URL` and `WORKCHORD_ADMIN_API_KEY`) and compares it with those merges. It also confirms that the candidate base contains them. On any difference it holds publication with the coordinator as owner (`reconcile_publication`) and names the reason and the prerequisite owner. If WorkChord began the run, dispatch withholds the launch receipt, keeps the slot, run and branch, and names the worker as `next_owner` to pause and reconcile. Dispatch never cancels the run or moves a branch.

## Starting from a reviewed predecessor

An ordinary dependency can proceed once its predecessor is Implemented or Accepted, unless the iteration requires merged prerequisites. A delivery dependency follows the server's acceptance rule and any verified merge requirement on its named target. To stack an ordinary dependent before merge, record the independent acceptance of the submitted commit in the operator-owned instance profile. Key the approval by the dependent task ID.

```toml
[dispatch.stacks."4"]
predecessor_id = 5
predecessor_version = 7
repository = "example/project"
pr_number = 11
branch = "reviewed-change"
head = "aaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaa"
base = "trunk"
base_head = "bbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbb"
verdict = "accept"
worker_actor_id = 8
reviewer_actor_id = 9
independent_review = "reviews/assessment.json"
independent_review_sha256 = "<SHA-256 of the retained file bytes>"
```

Keep the assigned reviewer's pre-merge assessment under the operator-owned instance profile directory, outside the checkout. The operator pins its file digest after verifying its origin. The assessment JSON binds the decision to the WorkChord instance, exact run, verification assignment and provider refs.

```json
{
  "instance": "https://workchord.example",
  "task_id": 5, "task_version": 7, "brief_revision": 2, "artifact_revision": 1,
  "run_id": 13, "worker_actor_id": 8, "reviewer_actor_id": 9, "review_assignment_id": 14,
  "repository": "example/project", "branch": "reviewed-change", "base": "trunk",
  "base_head": "bbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbb",
  "pr_url": "https://github.com/example/project/pull/11",
  "commit_url": "https://github.com/example/project/commit/aaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaa",
  "verdict": "accept"
}
```

The dispatcher reads the candidate from the current brief and artifact revision in progress history, then checks the successful run, assigned verifier, open pull request, refs and ancestry. Add `--prepare-stacks` to create a task checkout at the reviewed commit. A changed basis withdraws the handoff and preserves the prior checkout and queue rank. Consumption checks the stack again on both sides of the worker's atomic begin. If the basis changes during that call, the host records the run for worker reconciliation and withholds the launch receipt.
