# Run an external agent

WorkChord coordinates identity, assignments, execution ownership, evidence and
review. An external runtime executes the model and tools. The
`workchord-worker` executable installed with the backend delivers queued
outbound events; the `workchord-worker` **role package** guides an external
execution agent. Provisioning either does not start a model runtime.

## Upgrade to 1.8.0

Server 1.8.0 changes what role packages and clients read, with no
compatibility period. Upgrade the server and every agent runtime together:

1. Install the role packages from the 1.8.0 skill catalog: `workchord-pm`,
   `workchord-worker`, and the new `workchord-reviewer`. The catalog requires
   server 1.8.0 or later.
2. Move every verifier to `workchord-reviewer`, as described in
   [agent-team setup](agent-team-setup.md#move-reviewers-to-the-reviewer-package),
   and acknowledge each runtime's new handoff.
3. Update any client that reads `GET /api/agent/pipeline`: the
   `ready_for_agent` and `definition_ready_unassigned` lists are replaced by
   one `ready_to_assign` list, and every stage list is always present.
4. Expect a worker's claim-fenced `agent.blocker` task event to mark the task
   Blocked. Only the PM or a person removes the block.

For current Pipeline reads, use `GET /api/agent/pipeline/page` or the
`agent_get_pipeline_page` MCP tool. Read stage totals from `counts` and follow
`next_cursor` with the same stage and filters to read all tasks in a stage.
See the [PM Pipeline guide](../agent-skills/workchord-pm/references/api-and-mcp.md#read-the-pipeline).

## Provision and connect

1. Register identities, quota sources and model bindings in **Team → Members**
   before [agent-team setup](agent-team-setup.md). Use the current
   [portable master](../config/examples/agent-team-master.json), validate it,
   inspect its revision-bound plan, and apply only reviewed actions.
2. Deliver the secret-free handoff separately from the registration key.
   Load the key from the runtime's private environment. A connection reuses
   the registered identity. Provider credentials stay in the runtime's secret
   store.
3. Obtain the exact role version and checksum from the verified server catalog.
   Install those bytes, or use the tracked role adapter for the runtime:
   [Codex](../adapters/codex/workchord-agent-roles),
   [Claude Code](../adapters/claude-code/workchord-agent-roles) or
   [Antigravity](../adapters/antigravity/workchord-agent-roles). Regenerate all
   three with `scripts/build_agent_skills.py build-adapters --output-dir adapters`;
   CI fails when a committed adapter differs from the generated output. Missing or
   mismatched checksums stop delivery.
4. Send the exact `agent-team-runtime-ack-v1` fields from the current handoff to
   `POST /api/agent/team-setup/onboarding/acknowledge`, using only its restricted
   `X-Agent-API-Key`. Onboarding credentials cannot call ordinary REST or MCP
   operations until acknowledgement succeeds. Return the handoff's
   `runtime_instance_id` unchanged, and list `runtime-instance-identity-v1` in the
   acknowledged `server_features`; a different identity is refused. See
   [Identify the runtime instance](agent-team-setup.md#identify-the-runtime-instance).
5. Retain the acknowledgement digest. When revisions change, obtain the current
   handoff and explicitly refresh with `expected_previous_acknowledgement_digest`.
   A stale handoff or changed body does not authorize blind replacement.
6. Start the external runtime with its own provider/tool configuration. Verify
   actual provider access and availability separately from handoff checks.

After onboarding, REST uses `X-Agent-API-Key`. The web instance exposes
authenticated streamable MCP at `/api/mcp` (or the configured API prefix).
Local stdio MCP uses `MCP_AGENT_API_KEY` from the runtime secret store:

```bash
.venv/bin/workchord-mcp --transport stdio
```

Stdio MCP requires the backend's configured database environment. Remote
runtimes normally connect to the web instance's MCP endpoint or REST API.
Keep credentials and transient claim/fence receipts out of task text, prompts,
shared logs and artifacts.

## Give an agent its key

A desktop or sandboxed agent usually does not inherit the environment of the
terminal you exported a key in. Give it the key through a source it reads on
its own, never by pasting the key into chat. The role skills look in this order
and use the first one present:

1. The MCP client's own configuration, as a bearer token for `/api/mcp`.
2. `AGENT_API_KEY` (REST) or `MCP_AGENT_API_KEY` (stdio MCP).
3. The file named by `AGENT_API_KEY_FILE` or `MCP_AGENT_API_KEY_FILE`.
4. The default key file `~/.config/workchord/<role-skill>.key` (under
   `$XDG_CONFIG_HOME` when it is set), for example
   `~/.config/workchord/workchord-pm.key`.

The provisioning script can write the one-time key straight to that file:

```bash
python3 scripts/api_keys/create_agent_actor.py --role pm --name desk-pm --key-file
```

It creates the file readable only by you, refuses to overwrite an existing file
or to write inside a Git work tree, and prints the file path instead of the key.
Pass `--key-file PATH` to choose another location. Stdio MCP accepts the same
file through `MCP_AGENT_API_KEY_FILE`; a group- or world-readable key file is
refused.

An agent without a key can read `GET /.well-known/workchord/agent-connect.json`.
It needs no credentials and returns the auth mode, the capabilities and MCP
paths, where keys are read from, and the actor role and scopes for each role
skill. It never contains a key. Its `admin_read` field names the read-only
admin scope (`admin:read`) and the MCP tools an agent holding it can call to
read admin settings, team setup status and the model catalog, redacted and
audited.
A server built before this route may answer `200` with the web app's HTML page;
only a JSON body with `schema_version` `workchord-agent-connect/v1` is the hint.

## Run MCP without a person to approve calls

Every WorkChord MCP tool declares how it behaves, and a client can decide from
that declaration alone:

| Declaration | Tools | Hints |
| --- | --- | --- |
| Read | `get`, `list`, `search`, `preview`, `draft` and recommendation tools | `readOnlyHint: true` |
| Write | Every tool that creates or changes a record | `readOnlyHint: false`, `destructiveHint: false` |
| Removal | `agent_delete_project_milestone`, `workspace_delete_external_link`, `workspace_unlink_request_source` | `destructiveHint: true` |

All tools act only on WorkChord's own records and declare `openWorldHint: false`.
The declaration describes behavior; the actor key's scopes still decide what a
call may do.

Whatever the runtime, each role reads what the server advertises before it uses
an operation and follows the fallback when one is missing. The shared rules are in
[Agent role lifecycle for runners](runbooks/agent-role-lifecycle.md).

Codex asks for approval before any MCP tool it must assume is destructive, and
a tool that declares nothing is assumed destructive. `codex exec` has nobody to
ask, so it refuses the call and reports `user cancelled MCP tool call` or
`MCP tool call requires approval, but approval policy is never`. With the
declarations above, an unattended Codex session runs every read and write tool
and refuses only the three removal tools.

Set the approval mode on the `workchord` server entry when the default does not
fit:

```toml
[mcp_servers.workchord]
url = "http://127.0.0.1:8480/api/mcp"
bearer_token_env_var = "WORKCHORD_AGENT_KEY"

# A PM runtime that must remove milestones or links without a person:
[mcp_servers.workchord.tools.agent_delete_project_milestone]
approval_mode = "approve"
```

- `default_tools_approval_mode = "approve"` runs every tool without asking. Use
  it for an unattended runtime connected to a server that does not declare its
  tools yet; the actor key's scopes remain the limit.
- `default_tools_approval_mode = "writes"` asks before every tool that is not
  read-only, for an interactive session that should confirm each change.

An MCP call that was refused for approval never reached WorkChord and changed
no work state. It is a fault in the runtime's configuration, not in the server
or the actor key.

## Read the authoritative work decision

Read `/api/agent/capabilities` or `agent_get_capabilities`. Confirm identity,
scopes, current features, lease bounds and `max_parallel_work=1`. Read
`/api/agent/me/work` or `agent_get_my_work`:

| State | Runtime action |
| --- | --- |
| `start_assigned` | Use the exact server-selected assignment and queue revision |
| `resume` | Reconcile and resume the returned current run and live fence |
| `wait` / `no_work` | Honor server timing; select no substitute work |
| `attention_required` | Stop task-bound writes and request explicit recovery |

Fetch assignment-bound complete context before beginning and before submitting.
Use `task.brief` when present, including ordered criterion IDs/revisions and
verification instructions. Legacy Markdown is a fallback only when canonical
brief data is absent. Changed scope, criteria, assignment, topology or model
binding requires fresh context and an appropriate PM decision.

## Begin, renew and submit

Use the generated [REST/MCP operation reference](../agent-skills/workchord-worker/references/api-and-mcp.md).
Begin atomically through `/api/agent/me/work/begin` or `agent_begin_my_work`.
In enforced routing, supply the selected binding ID/revision and the observed
resolved model. Preserve the returned assignment, task version, run, claim ID,
claim generation and expiry in runtime-private state.

Renew before expiry with the exact current tuple and a deterministic
idempotency key. Submit through the typed submit command with current task
version, run and fence, bounded artifacts and criterion-level progress:
`criterion_id`, `criterion_revision`, `state: completed`, and evidence for each
current criterion. A successful execution resolves implementation work;
acceptance requires an eligible independent verifier or accountable human
reviewer with the current task, brief and artifact revisions.

### Pull request updates during an attempt

When WorkChord records an update of a linked pull request, from a GitHub webhook
or a refresh, the task gets a new version. A begun attempt stays valid if every
version since the worker's last begin or renew receipt is such an update, the
pull request was already linked in that receipt, and nothing else about the task
changed. This applies to first attempts and rework, over REST and MCP:

- Send the task version from your last begin or renew receipt as
  `expected_task_version`, as before. Renew, submit, fail, cancel and discovery
  reports accept it, and also accept each version recorded since. No extra read
  is needed. The receipt returns the new version, which you use next. My Work
  also shows the current version and stays at `resume`.
- After a renewal, use the version from the new receipt. An earlier one is refused.
- If an update was recorded since you began, the submission must deliver the
  current head. Name the pull request in `pr_url` and its head as `commit_url`.
  `commit_urls` may list your other commits. The server then decides:

  | `pr_url` names | Accepted commit |
  | --- | --- |
  | A linked pull request, open, merged or closed | Only its recorded head |
  | A pull request that is not linked | One full commit, but only when every updated linked pull request is merged or closed. The review checks the commit. |
  | No pull request | Only the recorded head of an updated linked pull request |

  Without `pr_url`, a single pull request in `artifact_links` counts as the named
  one. Any other linked and open pull request in `artifact_links` must have the
  same recorded head. A submission without a full commit, or with several and no
  `commit_url`, is refused.
- A refusal is HTTP 409 `submission_head_stale`. It lists the linked pull requests
  with their `recorded_head_sha`, and the next step. If that head is missing or
  older than your last push, the pull request has to be read from GitHub first.
  With a GitHub webhook this happens by itself. Without one, the PM or a person
  with edit rights runs the task's GitHub catch-up (`agent_run_github_catch_up`);
  a worker cannot start it. Then submit again in the same attempt. No requeue is
  needed. Where the server is not set up to read GitHub, the catch-up is refused
  as `github_reads_not_configured`; see
  [Let the server read GitHub](local-development.md#let-the-server-read-github).
- The server compares with the head it has recorded. It cannot see a push that
  nobody has recorded yet, so always submit your last push. Without an update
  since you began, the submission is not compared with a recorded head at all.
  The review compares the submitted commit again.
- Any other change still stops the attempt: a changed brief, title or priority,
  a link that was created, edited or deleted, or a version without a recorded
  cause. So does a refresh in which any pull request could not be read, even if
  it read the others. A read that is only older than the stored state changes
  nothing. A planning-only edit combined with a pull request update also stops
  the attempt. Ask the PM to recover it.
- One attempt can hold up to 500 updates between two receipts. Renewing starts a
  new count.

A queued assignment and a review have no such allowance. If an update is recorded
before you begin, the PM must requeue the assignment.

For a rejection, retain artifacts and the recorded criterion failures. The PM
makes the fresh rework/routing decision. In supervised routing, provisional
lineage remains blocked until an explicit supervised exact reassignment.
The worker resumes only from a fresh authoritative work decision.

## Record and confirm a release review

The assigned reviewer reads `agent_get_my_reviews`, then loads
`agent_get_complete_task_context` with the task and verification assignment IDs.
Check each criterion against the submitted task version, brief and artifact
revisions, and the exact commit or other submitted artifact.

Submit `pass` (accept) or `reject` (request changes) through
`POST /api/agent/me/reviews/verdict` or MCP `agent_submit_review_verdict`.
Use the assigned reviewer's identity, `assignment_id`, `expected_task_version`,
criterion evidence and, for rejection, a reason. For a model-bound review,
include the observed model and reviewed candidate digest. For a scoped evidence
packet, also acknowledge its SHA-256. Retain the idempotency key, rationale and
correlation ID so an interrupted request can be replayed exactly.

Before reporting independent acceptance, the release coordinator checks that
the receipt's `review_assignment` is fulfilled by the assigned actor for this
task. Open `GET /api/tasks/{task_id}/reviews/current` and confirm the current
projection contains a `review` with kind `review` and verdict `accept`. Match
its `reviewed_task_version`, brief revision and artifact revision to the
submission. The task timeline's `agent.verification_verdict` event identifies
the assignment, reviewer and decision. A later observation of the same commit
can advance the projection version while retaining the original verdict.
Older review rows can have an empty `reviewed_task_version`. For these rows,
WorkChord checks the fulfilled assignment, its matching verdict receipt and
the task timeline before counting acceptance.

Repository approvals and reviewer reports document the repository review.
A task closes only through a review. A plain status change to closed is
refused and names `POST /api/tasks/{task_id}/review`. For a task that was
already closed without an acceptance record, a person with review authority
who did not contribute to the work can record the acceptance that was given
with `POST /api/tasks/{task_id}/acceptance`. An owner
override remains visible in review history and contributes zero to the release's
independent acceptance count.

### Work delivered through a pull request

When the task's newest submission names a pull request, the task closes only
after WorkChord has a provider-confirmed merge of that pull request into the
project's target branch (when a merge rule names one) whose head is the
submitted commit. A pull request that is only linked to the task does not hold
it. Until then the task stays Implemented,
and a person's status close, review acceptance or owner acceptance is refused
with code `delivery_merge_pending` and a `merge_hold` that names the reason:
`draft`, `open`, `closed_unmerged`, `unconfirmed`, `not_linked`,
`wrong_target` or `stale_head`. Rejections are never held.

Servers that list `merge-approval-receipt-v1` (agent contract features and
`GET /api/auth/me`) keep the assigned reviewer's `pass` as a non-closing
approval instead of refusing it. The verdict response carries `merge_approval`:
the approval ID, the reviewed commit and task version, `state`, `close_ready`
and the current `merge_hold`. The review assignment stays open. Read the
receipt again with `GET /api/agent/me/reviews/{assignment_id}/merge-approval`
or MCP `agent_get_merge_approval`. Once `close_ready` is true, close the task
with `POST /api/agent/me/reviews/merge-close` or MCP
`agent_close_review_after_merge`, sending `assignment_id` and `approval_id`
with the usual idempotency key, rationale and correlation ID. That closure
records the accepted review and the `agent.verification_verdict` event, once.
A receipt whose task changed after the approval (new evidence, a new
submission, another status) has `state: stale` and can never close the task;
review the current submission again. A server without the feature either
closes on the verdict or refuses it.

A submission that names a pull request must also name one full commit: a
GitHub commit URL with the full SHA in `commit_url`, or exactly one such URL
among its `artifact_links`. Without it no merge can be confirmed as the
delivery, so an approval by an agent, a person or an operator is refused with
code `delivery_unidentified` and nothing is recorded. An approval stored
earlier without such a commit reads `state: stale` with `delivery_unidentified`
in `stale_reasons` and a `next_step`: request changes, submit the work again
with its pull request and commit, then review it again. Work that names no pull
request needs no commit.

A task closed before its pull request merged can return to Implemented with
the task command `hold_for_merge` (`POST /api/tasks/{task_id}/commands`, manage
permission). It keeps progress, execution attribution and review history, and
its `task_hold_for_merge` event records who had accepted which version.

## Handle interruptions and conflicts

Preserve the logical request and idempotency key after an ambiguous response.
Replay only identical supported content, then read current work and context.
Stop on expired/lost fences, stale versions or unauthorized scope; never
blindly resubmit against a newer version or select another task to recover.
Recorded [pull request updates](#pull-request-updates-during-an-attempt) do not
make a begun attempt stale.
Typed fail/cancel and PM recovery retain historical attempts and require
current ownership/revision inputs. A provider outage or missing credential is
an external blocker, not evidence that a higher model tier is needed.

## Keep a claim through a maintenance window

While an operator has a maintenance window open, a new begin, claim or run
start returns HTTP 409 `maintenance_window_admission_closed`. Retry it after
the window's planned end. Live work continues as usual. To keep a live claim
through the restart, read `GET /api/agent/me/maintenance-windows/current`,
acknowledge with `POST /api/agent/me/maintenance-windows/{window_id}/acknowledge`
and your task, claim ID, claim generation and run, then renew with at least
`minimum_lease_seconds`. Retry a request that fails during the outage with the
same idempotency key. A PM records
`POST /api/agent/me/maintenance-windows/{window_id}/notice-receipt`. See the
[maintenance window runbook](runbooks/control-plane-maintenance-window.md).

## Interpret readiness and routing

`configured` identifies server metadata; current acknowledgement identifies an
exact runtime declaration. `runtime_ready` means configuration and current
handoff checks pass. Task eligibility and fenced ownership are additional
checks. `availability_unknown` remains explicit without an independent
availability observation; advisory runtime observations from paired observers
are recorded separately and never change it or any dispatch decision (see
[advisory runtime observations](agent-team-setup.md#record-advisory-runtime-observations)). Model `matched` is consistency with a worker report;
it does not establish independent model attestation.

Routing `off` uses supervised compatibility commands. `shadow` exposes advisory
assessments without enforced autonomous selection. `enforced` requires current
topology readiness, assessment, preview and selected binding evidence. A worker
must use the mode and capabilities advertised by its deployment.

## Declare the harness session

When the runtime gives a worker its own session or conversation identifier, the
worker sends it once when it begins work, as run metadata:
`{"metadata": {"harness": {"kind": "claude-code", "session_id": "..."}}}`. `kind`
is a short lowercase runtime name and `session_id` is the runtime's identifier,
never a file path; malformed or credential-shaped values are refused. `trace_id`
stays the worker's per-attempt run ID, because one session can serve several
assignments. Like usage reports, the harness session is the actor's
declaration: it lets an independent observer match a run to the session that
performed it, and WorkChord stores it without verifying it.

When the server advertises `run-harness-sessions-v1`, the run's owner can also
declare a session while the run is running: `POST
/api/agent/me/runs/{run_id}/harness-sessions` with `{"kind": "...",
"session_id": "..."}` (agent key with `runs:write`), or the MCP tool
`agent_declare_run_harness_session(run_id, kind, session_id)`. Use it when the
runtime supplies the identifier only after begin, and again when the worker
resumes under a new session. The same rules apply as at begin. A run that began
without a session takes the first declaration as its `harness`; a repeated pair
changes nothing (`recorded: false`); a new pair is added after the earlier ones,
up to 20 per run. Only the actor that owns the run can declare, and only while
the run is running and its claim is current: another actor gets 403, a finished
run or a stale claim gets 409, and malformed or credential-shaped values get
422. The response, run list (`GET /api/agent/runs`), run detail and the
actor's own runs return `harness` (the first declared session) and
`harness_sessions` (every declared session, in order). The `harness_kind` and
`harness_session_id` filters of the run list match any declared session; given
together, they match one declaration. Without the feature, send a resumed
session in checkpoint event payloads, where it is kept but not searchable.

## Link the work to its code

When the server advertises `work-delivery-links-v1`, a worker records where a
task's code went. Begin takes an optional `branch_url`
(`https://github.com/<owner>/<repo>/tree/<branch>`); submit takes `branch_url`,
`commit_urls` (one `.../commit/<full-sha>` URL per commit) and the existing
`pr_url`. WorkChord links each URL to the task as a GitHub external link in the
same command, skips a URL the task already has, and refuses a URL of the wrong
kind or a short commit SHA. The older `commit_url` field still accepts any
reviewable URL; only a GitHub commit URL there becomes a link. Without the
feature, send none of the new fields, because the server refuses unknown fields.

The role skills name the branch `wc-<task-id>-<slug>`, end each commit message
with `WorkChord-Task: WC-<task-id>`, and name `WC-<task-id>` in the pull
request, so a commit or pull request also leads back to its task. A reviewer
checks the links against the reviewed diff before accepting. A PM counts a task
as done only with a commit or pull-request link or a stated reason why none
exists, and links a shipped release to its merge pull request or tag with
`workspace_create_release_github_link`.

## Record usage and evaluate outcomes

Follow [execution usage](execution-usage.md): report attempt totals with an
explicit source, provenance, interval, coverage and deterministic report ID.
Unknown counters remain unknown. Corrections require the current report digest
and preserve prior reports and price snapshots. Simulations have separate
totals, currencies remain separate, and reports remain unreconciled declarations.

Use [delivery analytics](delivery-analytics.md) to relate coverage to accepted
outcomes, review delay, rework and recovery. Explicit manual effort is separate
from elapsed duration. Independently reconcile actual provider receipts and
criterion-level acceptance before claiming delivery economics. Missing runtime,
reviewer or baseline observations remain unavailable.

Role references: [planner](../agent-skills/workchord-pm/SKILL.md) ·
[execution worker](../agent-skills/workchord-worker/SKILL.md) ·
[reviewer](../agent-skills/workchord-reviewer/SKILL.md) ·
[model routing](runbooks/model-aware-routing.md).
