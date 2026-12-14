# Events, Errors, And Recovery

Use this reference to report execution without leaking data and to stop safely
when state becomes uncertain.

## Emit Bounded Evidence

When `execution-usage-v1` is advertised, report usage for the exact run through
`POST /api/agent/runs/{run_id}/usage` or `agent_record_execution_usage`.
Declare `reporting_mode: attempt_total`, source, provenance, UTC interval and
coverage. Send provider/runtime-reported counters as named quantities; an
unavailable counter is `null`, while an observed zero is `0`. Do not derive
usage from planned effort, elapsed workflow time or model cost tiers. Name token
counts `input_tokens` (uncached input), `output_tokens`, `cached_input_tokens`
and `cache_write_tokens`; other names are kept but not priced. Add
`reported_cost` only when the harness shows real billed cost. On an API account,
send the report within 30 minutes of the run's end; until it arrives the default
run charge is booked as provisional.

Use a deterministic `report_id`. Exact replay returns the same receipt;
changed content under that ID conflicts. Append a correction with a new ID
and the current `expected_previous_digest` from the usage read. Corrections
preserve earlier reports; the current attempt total is counted once. At most
32 report revisions are retained per attempt. Reporting does not change task
execution evidence, its lease or acceptance.

Optional `reported_cost` requires its explicit currency. Optional
`pricing_basis` captures currency, reported unit, price amount/quantity,
source, quote time and version; it remains an immutable estimate basis.
Keep currencies separate. Use `provenance: simulated` for artificial inputs;
they are excluded from measured and reported-spend totals. All reports remain
actor declarations with `independently_reconciled: false`. Report explicit
manual human effort only with manual/simulated provenance, never inferred from
waiting or review duration. Include no credentials, prompts or private logs.

Prefer typed lifecycle actions when the server advertises them. Otherwise use
task/run event types consistently, for example:

| Purpose | Suggested event | Minimal payload |
| --- | --- | --- |
| Progress | `agent.progress` | completed, next step, risk, percent or checkpoint |
| Checkpoint | `agent.checkpoint` | durable artifact or verified intermediate state |
| Blocker | `agent.blocker` | blocker, impact, attempted checks, owner/action needed |
| Discovery | typed `agent_report_discovery` | Triage ID, impact, blocking classification |
| Final evidence | typed submit/fail evidence | criteria/results, checks, artifacts, residual risks |

A claim-fenced `agent.blocker` task event marks the task Blocked: its first
non-empty `blocker`, `summary`, `reason`, or `message` text (at most 1,000
characters) becomes the reason people see, and the task's Activity shows your
name. Write that text for a person. The task version does not change, so keep
using your current lease values. You never clear a block; the PM or a person
does.

Use server-defined event names when they differ. Keep payloads small and
structured. Include trace/correlation identifiers where supported. Never put
API keys, claim identifiers/fences, private prompts, credentials, personal
data, or raw large logs in an event. Store large evidence durably and link it.

Emit progress at meaningful checkpoints or before lease/recovery risk, not on
every tool call. Never use an event as a substitute for the authoritative task,
assignment, run, or claim transition.

The v1 server allows only `agent.progress`, `agent.checkpoint`, and
`agent.blocker` for agent-authored task events. Every other task-event name is
server-owned; do not imitate it. A JSON event,
metadata, or evidence object is capped at 100 top-level fields and 32,768
serialized UTF-8 bytes; event messages are capped at 4,000 characters, summary
and error text at 8,000 characters, and artifact links at 50. Keep packets well
below those limits and link large logs or artifacts.

Assignment-bound run events use the same three event names. In assigned-work
v1, every new task event needs a header idempotency key and every new run event
needs its payload idempotency key; both also require the current claim ID and
generation. Supervised-v0 events follow the narrower compatibility contract in
[api-and-mcp.md](api-and-mcp.md). Reuse a key only for the byte-equivalent
logical request. The server resolves an exact receipt before checking a
now-terminal fence, but rejects a changed event type, payload, trace data, or
fence request under the same key.

## Report Harness Quota

Check the source approved for the exact binding. A mixed runtime can use
`subscription`, `api`, or `free_local` depending on its assignment. Use these
reporting paths:

- For a paid API binding, report measured attempt usage through
  `agent_record_execution_usage` when `execution-usage-v1` is available. Supply
  observed quantities and coverage. Include cost and its pricing basis when
  measured. Leave a missing measurement explicit.
- For a `free_local` binding, WorkChord records run count and elapsed time.
  Record observed usage through the same attempt-usage operation when
  available. Skip supplier window reports.
- For a subscription binding, use the measured weekly windows below.

Read your subscription harness usage display (Claude Code `/usage`, Codex `/status`) right
after begin (within 10 minutes of the start) and again right after submit or
fail (within 30 minutes of the end). The pair can yield a measured share and a model weight
only for an eligible, isolated run. Short or overlapping runs can settle with
an estimate. Inspect the estimate flag and sample reason before attributing
usage to a model. Without the second measurement the run is flagged
`unmeasured`. Send each measurement with `agent_report_supplier_quota` or
`POST /api/agent/supplier-quota/measurements`:

- `windows`: every weekly window the display shows, each with `key` (`weekly`,
  or the sub-limit's name such as `weekly-opus`), `used_percent` and
  `resets_at`. Report a model-specific weekly limit as its own window, with
  `applies_to` naming its catalog keys. Send the windows even when nothing
  changed.
- `observed_at`, and always `harness` (for example `claude-code` or `codex`). A
  first measurement without a declared harness is refused with
  `supplier_harness_unknown`.
- `session_limited_until` only when the harness stops you at a short session
  limit (for example a five-hour window). Never report such a session window as
  a window.

When the harness stops you at a session limit, send the measurement with
`session_limited_until` set to the reset time it shows, record it in your
hand-off, and stop without retrying. The PM restarts your runtime at that time
and you resume the same assignment from the work decision; the next measurement
without the field clears it. When a weekly limit refuses the work, report the
window at its real percent and stop; the server holds dispatch until its
`resets_at`.

## Classify Discoveries

- **Blocking:** invalidates safe execution or an acceptance criterion. Stop and
  request PM action.
- **Confidence-reducing:** allows bounded progress but weakens certainty. Record
  it and follow the brief's escalation rule.
- **Non-blocking:** belongs outside scope without changing current success.
  Create linked Triage and continue only the current scope.

Do not create replacement tasks or self-assign discovery work.

## Handle Errors Deliberately

| Result | Required behavior |
| --- | --- |
| `401` | Stop; obtain corrected credentials through the secret-management path |
| `403` | Stop; request corrected least-privilege actor policy; do not seek a broader key |
| `403` on an agent write route | The scope check runs before request validation, so a missing scope is refused even when the request is also malformed. Fix the credential's scope (ask the operator) before you correct the payload |
| `403 human_identity_required` on a task comment | Agent keys cannot post task comments. Do not retry or seek another key. Put the evidence in the submission, in the run events and final report, or in a triage item, and tell the PM which comment a person must post. A design or decision the owner approved elsewhere is recorded by the PM or an operator as an owner approval record; never by you |
| `403` or `404` with `access_notice` code `no_project_membership` | Your principal holds no project role. Stop; give the PM or the owner the notice's `principal_id` and wait for a role |
| `409 owner_approval_required` | A prerequisite waits for the owner's approval. Only the PM or an operator records it. Report it; do not work around it |
| `404` | Refetch identity/work/context; stop if the authoritative object is gone |
| assignment/claim/version/fence `409` | Refetch full work and context; re-evaluate; never blind-retry |
| pagination `409 stale_cursor` | Discard the opaque cursor and restart the same read from its first page |
| `409 maintenance_window_admission_closed` | Start nothing new; keep renewing and submit or fail live work; retry the start after the window closes |
| `supplier_quota_exhausted`, `supplier_cost_limit_reached`, `agent_cost_allocation_reached`, `agent_cost_allocation_missing` | Stop; do not retry. Report the refusal detail to the PM; a weekly hold ends at its `resets_at` |
| `403 agent_permission_denied` on a usage or quota report | Your key holds none of the scopes the refusal names (the REST route and the MCP tool refuse alike). Follow its `next_step` (`grant_quota_report_scope`): report it to the PM, who names the agent and the scope to the operator (neither of you changes scopes); do not retry or seek another key |
| `403 request_integrity_required` | Read `reason`. `origin_not_allowed` comes with the received `origin`: it is not in the server's allowed origins (`CORS_ORIGINS`), so the operator adds it and restarts the server. `csrf_missing`: reload the session and send its `X-CSRF-Token`. Calls with an agent key do not meet this check; only a run that drives a browser session does. Report it; do not retry unchanged |
| `step_up_required` | A person must confirm in the browser; report it and do not retry |
| `400`/`422` validation | Correct the request or escalate; never retry unchanged. Over MCP the refusal is `agent_validation_error` with `errors` entries of `type`, `loc` and `msg`; a missing record is `agent_resource_not_found` |
| `429` | Honor retry timing; reuse the same key only for an identical idempotent request |
| timeout/`5xx` | Back off; re-read state before retrying; preserve the key for an identical supported operation |

If a terminal write times out and the operation lacks replay-safe idempotency,
do not guess whether it committed. Read current state. If still ambiguous,
stop and ask the PM/operator to reconcile it.

### When your runtime refuses an action

The refusals above come from WorkChord. Your own runtime can refuse an action
too: a permission prompt is denied, or a sandbox or safety check blocks a
command, a file write or a network call. Such a refusal is final for you:

1. Do not retry the action another way: not through another command, tool,
   script, transport or credential.
2. Do not ask another agent or session to perform it for you.
3. Report a blocker (`agent.blocker`) that names the exact action you tried
   (the command, file or call) and quotes the refusal text, and say what
   depends on it. Under a supervising coordinator, give it the same facts in
   your report instead.
4. Continue only with work that does not depend on the refused action. A
   criterion that needs it stays unmet in your submission.

The PM or the person accountable for the task decides what happens next.

## Stop On Lease Or Fence Loss

When renewal fails, expiry passes, or fencing is rejected:

1. Stop modifying task artifacts when another worker could observe or publish
   them; preserve local diagnostics safely.
2. Make no further task-bound writes with the stale claim.
3. Refetch `/api/agent/me/work`, the assignment-bound context,
   `/api/agent/me/claims`, and `/api/agent/me/runs` (or their exact MCP v1
   equivalents).
4. Report the last confirmed assignment, task version, run state, and expiry
   without disclosing claim/fence secrets.
5. Resume only if the server returns a fresh consistent `resume` tuple.

A claim can also end because the PM postponed the task (`task_postponed` and `execution_released` on the timeline). The assignment is cancelled, the run ends and the claim generation advances, so the same steps apply. Report the last confirmed state, then wait: postponed work is not offered again until its requirements are met and the PM dispatches it.

A run, claim or assignment can also come back cancelled with "Released by PM recovery" or "Drained from its actor" in its reason. The PM took the work away from you, for example because your runtime was seen as disconnected. Stop work on it, make no further task-bound writes, and poll `agent_get_my_work` (`GET /api/agent/me/work`). The task stays active and unowned until the PM requeues it or issues a new assignment; do not begin it again on your own.

Never claim a different task as a way to recover from lost ownership.

## Surface Inconsistent State

Return `attention_required` semantics and request recovery when any of these
appear:

- multiple current assignments or runs for an actor limited to one;
- active task without a valid execution assignment and live claim/run;
- running run after claim expiry or actor disablement;
- succeeded run while the task remains active;
- resolved task with a running run;
- accepted assignment whose task/claim belongs to another actor;
- accepted assignment whose bound task version no longer matches the current
  scope/criteria version;
- ambiguous v0 claim, activation, finish, resolve, or release response.

Include object IDs, public versions/statuses, last confirmed operation, error
code, and proposed reconciliation check. Exclude credentials and fencing
secrets.

When lease/fence loss prevents a safe server event, return that structured
attention report through the invoking orchestrator or PM/operator handoff
channel. Do not attempt a task/run mutation merely to persist the report.

The worker never reconciles stale ownership itself. The PM reads
`/api/agent/recovery` and invokes `/api/agent/recovery/{task_id}/requeue`, or
uses `agent_list_recovery_tasks` and `agent_requeue_recovery`. Treat a PM message
or notification only as a hint; resume only after `/me/work` returns a fresh,
consistent assignment tuple.

## End Failure Or Cancellation Safely

For v1, call the typed fail/cancel action once with current assignment,
task/version, claim/fence, run, idempotency, reason, evidence, and recovery
classification. Verify the returned state.

For supervised v0:

1. Append a concise blocker/failure event when the claim is still live.
2. Finish the running run as `failed` or `canceled`.
3. Release the claim.
4. Re-read state and give the PM the exact confirmed/unknown outcomes.

Do not close, resolve, reassign, requeue, or select replacement work after a
failure. The PM/recovery owner decides whether to rework, recover, defer, or
return the issue to Triage.
