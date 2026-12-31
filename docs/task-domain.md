# Tasks, briefs and delivery

Tasks can belong to a project backlog before they are committed to an iteration. A task keeps its ID and human owner when its schedule commitment changes. Neither ownership field authenticates a caller.

## Names people see

The interface uses these names on tasks:

- **Assignee**: the person or agent that does the task. It is the iteration
  capacity allocation behind `assignee_id`.
- **Reviewer**: the person or agent that checks the work and its evidence.
- **Owner**: the durable human owner, `owner_profile_id`. A task shows it when
  that person differs from the Assignee. Projects and initiatives have one owner
  each, shown as **Owner** on their own pages.
- **Labels**: names that organize tasks and requests.
- **Waits for**: the prerequisite tasks that must finish before this task can start.
  These are local schedule dependencies, separate from delivery prerequisites.
- **Earliest start** and **Due by**: the date limits for the task, the earliest
  day it may start and the latest day it should finish.
- **Effort**: entered in hours. The day equivalent is shown as a hint, using the
  calendar's nominal workday.

## Capture and schedule

`POST /api/projects/{project_id}/backlog` accepts the task creation contract without an iteration. Existing `POST /api/iterations/{iteration_id}/tasks` requests retain their iteration scope. Backlog tasks require a project and cannot have a capacity allocation.

`GET /api/tasks/{task_id}/actions` returns permitted commands and reasons unavailable commands cannot run. `POST /api/tasks/{task_id}/commands` takes an action, `expected_version` and a reason. Available actions include manual start and resolution, blocking, cancellation, reopening, and committing or returning work to the project backlog. A commitment also supplies `iteration_id`.

Cancellation retains lifecycle history and invalidates agent execution ownership. Canceling an active claim requires the current claim generation, running run IDs and live assignment IDs returned by the actions endpoint. Reopening invalidates current acceptance. Agent execution continues through the assigned-work protocol with its current claim fence; manual execution is for humans.

## Planning-only edits and issued work

Every change to a task raises its version, and editing a summary task also raises the versions of its subtasks. An agent assignment is bound to the task version it was issued for. Normally a new version makes a queued or accepted assignment stale (`assignment_task_version_stale`), and the work comes back through recovery.

A few fields only organize the plan and never change what the assignee or reviewer must do. These are the planning-only fields:

| Field | Meaning |
| --- | --- |
| `milestone_id` | The project milestone the task counts toward. |

If an edit changes only planning-only fields, a queued or accepted assignment on the task stays valid. So do assignments on the subtasks of an edited summary task. The run, the claim, routing (model-aware assignments included) and the recorded progress and evidence are all kept. The task still gets a new version, so editors must reload before writing again. The kept assignment still needs its original authenticated dispatch or begin receipt. Ownership, team, review policy and model bindings must also be unchanged. If any of these checks fails, the assignment goes stale as usual. It also goes stale if the same request or batch changes anything else about the task, including one of its delivery prerequisites. Each kept assignment adds a `task.execution_planning_window` event to its task's timeline, with `window_kind: "planning_only_edit"`, the changed `fields`, the edited task and the assignment IDs.

Every other field is an execution input. These include the title, description and brief, assignee, waits-for dependencies, project, dates and date limits, effort, priority, labels, the deferred and optional flags, and source fields. An edit that changes any execution input still makes issued work stale, even if it also changes a milestone. To restart that work, use a recovery requeue.

Recorded updates of a linked pull request also raise the task version. They keep an attempt that has already begun valid, but not a queued assignment. See [Pull request updates during an attempt](external-agent-runtime.md#pull-request-updates-during-an-attempt).

## Deferred and optional work

`is_deferred` and `is_optional` are scheduling policy fields inherited through a task's complete ancestry. Deferred leaves are excluded from active required work and ordinary queue/execution eligibility. Optional leaves remain distinguishable from required commitments. Structural parents do not add delivered work; canceled and deferred work do not increase required completion or acceptance denominators. Deferral retains identity, content and history. Use the current actions projection to determine which commands are available after policy or ownership changes.

Scheduling day boundaries use the project's IANA timezone, with the availability calendar used for work without a project. An author's recorded-time work date remains an explicit local date with its separately selected timezone. Capacity reflects current shared calendars and absences; task recovery points restore their supported planning state while those shared inputs remain current.

## Postponed work

`postponed` is a task status. It stops planned, active or resolved leaf work by a recorded decision, without canceling it, and records what must be true before the work resumes. Only the project's PM actor, a project manager or a workspace operator can postpone or reactivate work.

`POST /api/tasks/{task_id}/postpone` takes `{expected_version, reason, requirements}` and at least one requirement:

- `{"kind": "predecessor_accepted", "task_id": ...}`: the named task is accepted.
- `{"kind": "date", "on_date": "YYYY-MM-DD"}`: the day arrives in the task's working time zone. It must be after today.
- `{"kind": "owner_decision", "description": ...}`: the owner records the described decision.
- `{"kind": "linked_resolved", "task_id": ...}` or `{"kind": "linked_resolved", "triage_item_id": ...}`: the named task or triage item is resolved. A task is resolved when it is resolved or closed. A triage item is resolved when it is accepted, declined, marked as a duplicate or converted, which means any status except new and snoozed.

A requirement that can never hold, such as a canceled task, or that already holds, such as an accepted predecessor, a resolved task or triage item, or a past date, is refused. Work named by a requirement of an open postponement cannot be deleted. A task delete, an iteration delete, an unmerge that deletes the parent, or a restore that would remove such a task is refused with `reactivation_requirement_referenced`. Reactivate the postponed task first. A task named only by an earlier, closed postponement can be deleted, and that history keeps the requirement with no target.

Postponing work with a live claim, assignment or run releases them through the same fenced path as cancellation. Supply the `claim_generation`, `running_run_ids` and `live_assignment_ids` from `GET /api/tasks/{task_id}/actions` as `expected_claim_generation`, `expected_running_run_ids` and `expected_live_assignment_ids`. If ownership changed after that read, the command is refused with `execution_ownership_changed`. The release is recorded on the task timeline as `execution_released`. Agents must take new assignments after the work is reactivated. The task is not canceled, and its brief, progress, evidence, artifact trail, dates and execution provenance are kept. New evidence is not recorded while the work is postponed.

`POST /api/tasks/{task_id}/reactivate` takes `{expected_version, reason}`. It returns resolved work to `resolved`, and planned or active work to `planned`, where it starts again through the usual commands. `GET /api/tasks/{task_id}/postponement` returns the open postponement, or the most recent one: who decided, when and why, the released execution, each requirement and, after reactivation, who reactivated the work, why and to which status. The actions endpoint reports `postpone` and `reactivate` availability. `GET /api/tasks/capabilities` lists `task-postponement-v1` when the server supports these commands.

### Agent tools

A PM agent postpones and reactivates work with the same commands and the same authority as the REST routes. The MCP tools are:

- `agent_postpone_task(task_id, payload, idempotency_key, rationale, correlation_id)` with `{expected_version, reason, requirements, expected_claim_generation?, expected_running_run_ids?, expected_live_assignment_ids?}`, as for `POST /api/tasks/{task_id}/postpone`.
- `agent_reactivate_task(task_id, payload, idempotency_key, rationale, correlation_id)` with `{expected_version, reason}`, as for `POST /api/tasks/{task_id}/reactivate`.
- `agent_get_task_postponement(task_id)`, as for `GET /api/tasks/{task_id}/postponement`: the reason, who decided, the released execution, and each requirement with `met` and `met_at`.

The two write tools are audited planning commands that need a task write scope (`tasks:write`, `planning:write` or `admin`), an idempotency key, a rationale and a correlation ID; a repeated key replays the receipt. The receipt's `result` is the same `{task, postponement}` body the REST routes return. They are refused for a worker or reviewer agent, for a credential without write scope, for read-only access, and for a PM of another team, with the REST routes' error codes (`postpone_decider_required`, `permission_denied`, or not found). The read tool needs read access to the task's project. Recording the owner decision is not an agent tool; only the workspace owner does it, through the REST route.

`agent_list_ready_tasks` returns only planned work, so postponed work is never queued or claimable. `workspace_list_project_tasks` returns postponed tasks with `status: "postponed"`, and its optional `status` argument (`planned`, `active`, `resolved`, `closed` or `postponed`) keeps only the branches of the task tree that hold work in that status. The agent contract lists `agent-task-postponement-v1` and `GET /api/auth/me` lists `postponement-agent-tools-v1` when these tools exist.

### Automatic reactivation

Nobody has to watch for the requirements. When the last unmet requirement of an open postponement becomes true, the server reactivates the task itself, to `resolved` if it was postponed after resolution and to `planned` otherwise. The postponement closes with the trigger `requirements_met`, no person is recorded as reactivating it, and the task timeline's `task_reactivated` entry names the requirement that completed it and lists every requirement with when it was met. A `task.reactivated` webhook event carries the same record for subscribers, and the status change email to the iteration manager names the requirement.

Each requirement kind is evaluated when its facts can change:

- `predecessor_accepted`: when the named task is accepted.
- `linked_resolved`: when the named task becomes resolved or accepted, or the named triage item is accepted, declined, marked a duplicate or converted. A snoozed item is not resolved.
- `date`: on the periodic date check, once the day has come in the project's time zone (the iteration calendar's time zone for work outside a project). Only the worker process runs it, every 15 minutes: it does not run under `--once` or when `OUTBOUND_DELIVERY_WORKER_ENABLED=false`, and without it a date requirement is only noticed when another trigger evaluates the task. A check that finds nothing to change changes nothing, including the planning revision.
- `owner_decision`: only when the workspace owner records it with `POST /api/tasks/{task_id}/postponement/requirements/{requirement_id}/decision`, which takes `{expected_version, decision}`. A project manager, a PM agent or an operator who is not the owner cannot record it, and nothing else satisfies it.

A requirement stays met once it has been met. A closed summary task counts as an accepted predecessor. Snapshot and backlog restores are not triggers; the periodic check picks up anything they changed. Reactivating work to `resolved` with the command also evaluates the postponements that wait for it. Two triggers arriving together are serialized, so the task is reactivated once. The task detail (`GET /api/tasks/{task_id}/detail`) carries `postponement` for postponed work: the reason, and each requirement with `met` and `met_at`.

Only these two commands move work into or out of `postponed`. A status change, a bulk status change or a task update that names `postponed` is refused, as is any other status change of postponed work. Canceled postponed work stays postponed; reopening it returns it to its open postponement. A summary task is postponed when all its leaves are postponed. Alongside other leaves, a postponed leaf counts as not started. An iteration or backlog restore that would move a task into or out of `postponed` is refused with `restore_conflicts_with_task_postponement`.

### Postponed or deferred

Use deferral for backlog work that should stay out of the schedule and not start yet, with no particular condition for its return. Deferral is a scheduling policy inherited through the task's ancestry. It does not change the task's status, it blocks only the start of planned work, and it records no reason or requirement.

Use postponement when work must stop, including work that has already started or been resolved, until a known condition holds. Postponement changes the status, releases live agent execution and records the reason and the reactivation requirements. The two are independent: deferred work can be postponed, and removing deferral from postponed work leaves it postponed.

## Estimates

`effort_hours` is authoritative; it is the value people enter in the task form. `effort_days` is derived using `nominal_day_hours`, independent of personal availability and productivity coefficients, and the form shows it as a hint. A calendar declares its nominal workday; the compatibility default is eight hours. Inputs supplying both units must agree. Hours are rounded to six decimal places.

Unknown effort is `null`; zero is a known zero. `estimate_provenance` distinguishes `unknown`, `assumed` and `estimated`. Forecast scheduling requires a positive estimate and reports unavailable work and prerequisites explicitly. Manual human work can start without an estimate or forecast dates.

Changing an iteration's calendar refreshes the nominal workday and derived days for its tasks while retaining authoritative hours and estimate provenance.

New tasks retain unknown effort until an estimate is supplied. A capacity allocation does not imply a human owner. Preserved historical provenance remains distinct from explicit ownership and estimates.

## Briefs and evidence

The `brief` object contains a schema version, goal, context, scope, exclusions, acceptance criteria, verification approach and artifact expectations. Each criterion has a stable ID and a content revision. Reordering preserves the ID; changing its wording or verification increments its revision. Brief edits use the existing task version and invalidate stale execution context.

`PUT /api/tasks/{task_id}/brief` accepts `{expected_version, brief}`. Legacy descriptions remain editable until deliberately converted. `POST /api/tasks/{task_id}/brief/convert` previews conversion by default; `apply: true` applies it with the supplied version. Supported English and Russian headings and checklist items are parsed conservatively. Original text and unresolved conversion notes remain available. Historical checkmarks do not establish acceptance.

After conversion, Markdown is derived from the canonical brief. A conflicting legacy description write is rejected. AI suggestions and template defaults supply draft fields; the user chooses which fields to apply.

A template's structured brief takes precedence over its legacy description and checklist. Applying it to a new task preserves its content and creates new criterion IDs at revision 1. Dependency changes invalidate current progress and acceptance through both task updates and individual dependency commands; prior evidence remains in history.

`POST /api/tasks/{task_id}/progress` saves criterion states, evidence and artifact links separately from acceptance. It requires the current task version and criterion revisions. An agent supplies criterion progress through its fenced assigned-work submission.

`POST /api/tasks/{task_id}/review` records an independent acceptance or rejection with the current task, brief and artifact revisions and a reason. A reviewer cannot accept work they executed or whose current progress evidence they authored; [an owner closes work they did themselves](#an-owner-closes-their-own-work) in a different way. Existing privileged override policy requires explicit operator authority and a recorded reason. Ordinary task review cannot replace a work package's trusted verifier protocol; package verification is bound to its captured task, brief and artifact context. Historical verdicts remain available after later edits invalidate acceptance.

Under `require_different_review_publisher`, ordinary acceptance needs a pass from an assigned agent verifier with a verified publisher, so a person's review is refused with `verified_publisher_review_required`. A signed-in workspace owner or operator can accept one resolved task anyway with `POST /api/tasks/{task_id}/owner-acceptance` and `{expected_version, brief_revision, artifact_revision, reason, evidence}`. The request needs the task's current version and brief and artifact revisions, and a non-empty `reason`. The project policy stays on: the override covers only that task at those revisions in that request, and every other task in the project still needs a verified publisher. All other acceptance checks still apply: current criterion evidence, delivery prerequisites, work-package verification and replacement holds. An owner who executed the work or authored its current evidence must also send `X-Review-Override: true`; the body `reason` is the reason recorded for it. On this path the header waives only that self-review rule, never criterion evidence or any other check. The admin API key and a trusted-local install with no signed-in person cannot use this path; sign in as an owner or operator first. The command refuses:

- `owner_acceptance_required`: the caller is not a signed-in human workspace owner or operator. A project manager, a reviewer, an agent, the operator API key, a paired observer and a trusted-local browser with no signed-in person are all refused.
- `override_reason_required` (or a validation error): the reason is missing or blank.
- `owner_override_not_required`: the project does not require a different review publisher and somebody else did the work. Use an ordinary review instead.

The acceptance is recorded as an owner override, never as an independent review. In `GET /api/tasks/{task_id}/reviews` and `/reviews/current` its `kind` is `owner_override`; ordinary reviews have `kind` `review`. The task timeline gets an `owner_acceptance_override` event with the reason. Every command audit row the request writes carries the reason and `owner_acceptance_override_task_ids`. In `GET /api/tasks/delivery-metrics`, `owner_override_acceptance_events` counts these acceptances separately. They are still included in `acceptance_events`.

### An owner closes their own work

In a project that does not require a different review publisher, a signed-in workspace owner or operator can close a task they did by hand themselves: they accept it as owner and give a reason. Once an agent has worked on a task, somebody who did not contribute has to review it, even if a person finished the work later.

The command is the same `POST /api/tasks/{task_id}/owner-acceptance`, without the `X-Review-Override` header. The record is an owner override, as above, and never an independent review. What decides is who executed the task, not its `execution_mode`: the caller must be its recorded executor, and the task's history must show that signed-in people took every step that began, resumed or ended the work.

- An agent worked on the task when it started the task, took finished or closed work back to active, set work to resolved or returned closed work to resolved, whoever finished it afterwards. An agent run in any state, a begun assignment, a claim, evidence an agent submitted, a work package and a provenance record that names an agent count as well. Evidence an agent wrote counts even after a person replaced it.
- Planning and reviewing are not work on the task. An agent may have filed it, written its brief, assigned it, left a note on it, canceled it, or reopened it before anybody had started. It may have postponed it and moved it back into the plan, and it may have accepted or rejected it in review. An assignment that was offered, queued or canceled and never begun does not count either, because beginning one always records a run.
- A step that names no signed-in person leaves open who worked, so the work needs another reviewer too. This holds for a change with the admin API key, by GitHub automation, or in a trusted-local browser without a signed-in person, and for work whose status came from an imported file. A task that was deleted and restored has lost its history, and older records may not name anybody.
- A task that replaces or supersedes another one takes over that task's history for this rule.

This suits a task that asks the owner for decisions. The owner starts it, saves each decision as the evidence of its criterion, submits it for review and accepts it as owner, all under **Work and review**. The decisions stay readable on the closed task.

`GET /api/tasks/{task_id}/actions` lists `accept_as_owner` for a signed-in owner or operator on a resolved task, with what still holds it; other callers do not get the entry. Every other acceptance check applies. The refusals name the step to take:

- `independent_review_required` on an ordinary review of the owner's own work: accept it as owner. On an owner acceptance it means that an agent worked on the task, that the history does not show that signed-in people did all of the work, or that the caller contributed to work somebody else finished: ask a reviewer who did not contribute.
- `criterion_evidence_missing` and `brief_evidence_stale`: save the current evidence of every criterion, then accept as owner.
- `review_requires_resolved_leaf`: finish the work and submit it for review first, clear Deferred if the work is deferred, or reopen it if it is canceled.
- `task_blocked`: remove the block first.
- `task_replaced`: review the task that replaces this one.

### Owner approval as a start gate

When a brief sets `owner_approval_gate` to `true`, work that depends on the task starts only after the owner's approval of it is recorded. Accepting or closing the task is not that approval, and recording the approval does not close the task. The task view says so on the approval form. Above its parts it says whether a gate has an approval recorded, and on planned work which prerequisites it still waits for. A recorded approval meets the gate whatever revision of the task it was recorded for; the view says when every record is for an earlier revision. A workspace operator or the project's PM agent records it, on the owner's instruction and with a reason, with `POST /api/tasks/{task_id}/approvals` or `agent_record_owner_approval`.

Planned work that waits for such an approval carries `owner_approval_wait` on task reads, task lists, the task detail, the agent pipeline, the ready-task list, assigned work and task context. The start refusal `owner_approval_required` uses the same rule. The field is absent when no approval is missing. It holds:

- `total` and `gates`: all waiting prerequisites are counted, and the first 10 by task ID are listed. Each names its `task_id`, `title`, `status` and whether it is `accepted`. For a prerequisite the caller cannot read, `title`, `status` and `accepted` are null; `task_id` and the fields about recording are given as for any other prerequisite.
- `can_record`, `record_blocker` and `record_commands` on each gate: whether this caller may record the approval, why not, and the route and tool that record it.
- `next_step`: `record_owner_approval` for a caller who may record it, `ask_approval_recorder` for everyone else, and `move_approval_gate` when the prerequisite is a summary, on which no approval can be recorded.

`GET /api/iterations/{iteration_id}/planning-readiness` counts, in `tasks_waiting_on_owner_approval`, those of them that are planned leaf tasks of the iteration, leaving out canceled and deferred work (a task under a deferred parent is deferred too). It lists up to 20 in `owner_approval_waits`: first those where one of the first 10 listed prerequisites is implemented, closed or unreadable to the caller, then the rest, each group by task ID. Prerequisites beyond the tenth do not affect the order. The Blockers section of Plan shows this list. The Blockers checkpoint reports the count under the reason code `owner_approval_required`, whatever its state is. The wait does not change the state of any checkpoint, because the plan can be complete while a start waits. `agent_readiness` does not judge the wait either.

### Routing: first rung, escalation and reviewer

A brief can carry `routing`: the `first_rung`, the `escalation` ladder, `escalate_after_failed_runs` (default 2), `after_last_rung`, the `reviewer` and free `notes`. Each rung and the reviewer name a model catalog entry by `catalog_key`; `harness` is a label for people. When the routing is saved, the server fills each entry's `effort`, `publisher_key` and `configured_model_alias` from the catalog and refuses an unknown or disabled entry. The reviewer may name the `profile_id` to pass as `reviewer_profile_id` at dispatch, and `instructions` for what the review checks. The derived Markdown gets a Routing section after Verification. A brief write that leaves out `routing` keeps the stored routing; `routing: null` removes it. Routing names who executes and reviews, not what is accepted. A change to the routing alone keeps the brief revision, criterion progress and every record bound to them, such as manual provenance. Like an assignee change, it moves the task version and clears acceptance, through the brief write as well as the task update. The description is rendered again, and the timeline gets a `brief_routing_changed` event with the previous and new routing. The brief revision therefore does not cover the Routing section's free text (`notes`, the reviewer's `instructions`, `after_last_rung`, `harness`); changes there are recorded only by `brief_routing_changed`. A change to any other brief field is an ordinary brief edit. A routing that names no first rung, escalation or reviewer, such as `{}`, is stored as no routing.

The server checks the routing when the assignee or the routing changes, in `PUT /api/tasks/{task_id}`, task creation, the brief write, `/iterations/{id}/tasks/batch-update`, the agent planning patch and the `set_assignee`, `clear_assignee` and `auto_assign` bulk operations:

- `first_rung_not_assignee_model` (conflict): the first rung is not a model bound to an active agent of the assignee row's profile.
- `reviewer_shares_assignee_publisher` (conflict, under `require_different_review_publisher`): the reviewer's publisher is the assignee's, the first rung's, or that of a contributor review provenance already records for the task (runs and manual provenance records).
- `reviewer_publisher_unknown` (conflict, under the policy): the reviewer's catalog entry has no publisher.
- `reviewer_has_no_verifier` (conflict under the policy, otherwise a warning): no active verification profile other than the assignee's runs the reviewer's model.
- `reviewer_profile_is_assignee_profile` (conflict): the reviewer profile is the assignee's profile.
- `routing_removed` (conflict under the policy, otherwise a warning): the same change reassigns the task and removes its routing.
- Warnings: `reviewer_shares_escalation_publisher`, `reviewer_missing`, `reviewer_profile_lacks_model`, `contributor_publishers_unknown`, `first_rung_missing`, `assignee_models_unknown`, `reviewer_is_first_rung`, `catalog_entry_unavailable`, and `routing_in_text` for a brief that names its routing only in text. With a suggestion, `suggested_first_rung_lower` and `suggested_first_rung_missing_qualifications` say what the new first rung gives up.

Publishers are read from the current catalog entries, not from the values stored in the routing. The check does not model the owner acceptance override: a reviewer that conflicts with the policy is reported even though an owner could still accept the work by override.

The project's `routing_conflict_mode` decides what a conflict does. `refuse` (the default) answers 409 `routing_inconsistent` with `routing_check` in the detail and changes nothing; `warn` saves the change. Either way the answer's `routing_check` holds the issues, a consistent `suggestion` and the `suggested_reviewer`. The suggestion moves the first rung to the assignee's default model, turns ladder rungs of the vendor the task leaves into step-ups of the new vendor, drops rungs whose catalog entry is disabled, and picks a reviewer that some verification profile runs; under the policy that reviewer comes from a publisher outside the assignee, the first rung and the recorded contributors. Send `routing_resolution: "apply_suggestion"` with the change, or in the bulk operation's `payload`, to save the suggestion with it. In a bulk preview, `routing_check.applied` marks the routing the change would save and `changes.routing` shows it; with an unchanged assignee, `apply_suggestion` repairs the routing in place. Changing `routing_conflict_mode` needs an operator, like the publisher policy.

`GET /api/tasks/{task_id}/routing/check?assignee_id=` checks the current routing against the current or a proposed assignee without changing anything. A single-task read (`GET /api/tasks/{task_id}`, `GET /api/tasks/{task_id}/detail` and the MCP task read) carries the same check for the current assignee in `routing_check`, so an operator or a team's PM can read it without updating the task. `POST /api/tasks/{task_id}/routing/convert` with `{expected_version, apply, routing?}` moves routing named in the brief's context and verification into `routing`. It recognises "First rung: …", "Reviewer: … at … effort", "After two failed acceptance runs the task moves to …", "Independent review by …" and the inline "first rung … @ …; escalation … @ … -> …" form. A sentence is replaced only when the parenthesised key or the named model is exactly one enabled entry's key or alias, at the stated effort ("default" means an entry with unknown effort). Others stay in the text and are listed as `unresolved` until a supplied `routing` settles them. Only the line a sentence came from is tidied. A conversion that finds nothing leaves the brief untouched, and an empty routing is never stored. For a brief that already has routing, a later conversion fills only its empty parts or removes sentences that repeat it. Every replaced sentence is kept in `routing.source_text`, which is never rendered. A conversion edits the brief's text, so it is an ordinary brief edit: it creates a brief revision and clears current criterion progress. The preview's `resets_progress` is true when applying would clear progress the task has. MCP clients use `agent_get_task_routing_check` and `agent_convert_task_routing`.

## Manual provenance for work resolved outside recorded runs

Under `require_different_review_publisher`, a verifier needs to know who executed the work. Work that was implemented locally and merged as a pull request outside WorkChord runs, and then marked resolved, has no runs and no authenticated `start_manual`/`resolve_manual` history, so a verification assignment is refused with `verification_publisher_unverifiable`. Recording manual execution afterwards is not possible, because `start_manual` needs planned work. Record its provenance instead. The task stays resolved, and a normal independent review follows.

Send `POST /api/tasks/{task_id}/manual-provenance`, `POST /api/agent/planning/tasks/{task_id}/manual-provenance` with the usual planning command headers, or the MCP tool `agent_record_manual_provenance`, with `{expected_version, artifact_revision, executor, head_commit_url, commit_urls, pr_url, base_commit_url, reason}`:

- `executor` names who executed the work: `{"kind": "human", "principal_id": ...}` or `{"kind": "agent", "actor_id": ..., "model_binding_id": ...}`. A human's linked profile counts as theirs. An agent's profile, model binding and publisher are captured at the moment of the record. Without `model_binding_id`, the actor's enabled default binding is used. A named binding must belong to the actor, but it may since have been disabled, or its catalog entry retired, because the work may predate that; the catalog entry's publisher at the moment of the record is kept. An agent executor must belong to the task's project, through its project membership or an assignment on a task of that project; otherwise it is refused with `manual_provenance_executor_outside_project` before any binding detail is read. An agent whose binding has no publisher, or an actor without a profile, is refused with `manual_provenance_executor_unattributable`.
- `head_commit_url` is the delivered head as an immutable GitHub commit. `commit_urls` lists every commit the executor contributed; the head is always included.
- `pr_url` names the pull request that carries the head, or `base_commit_url` names the commit the work started from. One of them is required. A `pr_url` must already be the task's own evidence: one of its progress artifacts or a GitHub link on the task (`manual_provenance_pr_not_task_evidence`).
- `artifact_revision` must be the task's current artifact revision, and `reason` says why the work ran outside recorded runs.

Before anything is written, the candidate goes through the same GitHub check a verifier's pass uses. The record is refused with `manual_provenance_candidate_unverifiable` when the review could never pass. `attribution_gap` says why, and `offending_sha` names the commit when there is one:

- `commit_attribution`: a commit of the pull request or range is not in `commit_urls`.
- `coauthor_trailer`: a commit message has a `Co-authored-by:` trailer, so its other contributors stay unverifiable. Commits with co-author trailers cannot be attested this way. This includes commits from tools that add such trailers automatically.
- `head_mismatch`: the pull request's head is not the declared head commit.
- `github_unavailable`: GitHub could not be reached, answered with an HTTP error other than not found, or sent a response that is not JSON. Retry later.
- `candidate_unverifiable`: GitHub does not show the declared commits as one verifiable candidate. This includes a pull request or commit GitHub reports as not found (check the URL and repository access) and a response that does not describe the candidate.

Only a signed-in workspace owner or operator, a project manager, or the project's PM agent can record provenance. The operator API key, a trusted-local browser with no signed-in person, a paired observer, reviewers and other agents are refused with `provenance_recorder_required`. A human executor carries no publisher, so only a signed-in person can attest one; the PM agent is refused with `manual_provenance_human_recorder_required`. A PM agent recorder is itself counted as a contributor under the publisher of every enabled model binding it has, so each of those bindings must declare a publisher (`manual_provenance_recorder_unattributable`).

The task must be resolved, uncanceled leaf work (`manual_provenance_requires_resolved_work`). It must have no agent runs, agent execution events, claims, live or fulfilled execution assignments, or authenticated manual execution of the current artifact (`manual_provenance_execution_recorded`); such execution supplies its own provenance. A record never contradicts authenticated manual execution (`manual_provenance_executor_conflict`). For a task in manual execution, only the person executing it can be named, or any human if no person is recorded. In scheduled mode, every status change records its caller, for example a manager resolving the task through the status route. That person is not evidence of execution, so any executor can be named. A task holds at most 50 records (`manual_provenance_record_limit`). Stale versions and revisions and malformed URLs are refused with 409 or 422.

A record cannot be withdrawn or overridden by a later one. Its executor, and its agent recorder, stay contributors of the task. If a record names the wrong executor, record a clean replacement of the task (see below) and deliver the work there.

The record does not change status, progress or evidence, and it does not reopen or accept the task. The task's version advances, the response returns the record, and the task timeline gets a `manual_provenance_recorded` event with the recorder, executor, commits and reason. Every command audit row of the request carries the reason.

Every record keeps counting for review independence, also after a rejection and rework:

- An agent executor is an ordinary contributor, and its recorded commits stay attributed to it. A verifier with the executor's actor, profile or publisher fails independence (`verification_publisher_not_independent` for the publisher).
- A PM agent recorder is a contributor in the same way, so a verifier on the recorder's publisher fails too.
- A human executor is reviewed like authenticated manual execution: the verifier must be a separate automation-enabled verification profile.

Only the latest record supplies the review candidate, and only while the task has no runs and its brief and artifact revisions are unchanged.

A verification assignment whose candidate is already known to be unverifiable is not created. It is refused with `verification_candidate_unverifiable`, and `missing` names the absent facts. The refusal names only a remedy that can help:

- Without runs or authenticated manual execution, `remedy` points at the manual provenance command. This includes a task whose only human-executor record went stale after a brief or artifact change.
- With authenticated manual execution, the refusal asks for exactly one pull request linked to the task, or a resubmitted artifact with a pull request or compare URL.
- With runs, the runs must supply a submitted candidate.

When manual execution is missing, the `verification_publisher_unverifiable` refusal includes the same `remedy`.

## Clean replacement of unattributable work

Under `require_different_review_publisher`, every run of a task counts as a contributor, and a reviewer needs a known publisher that differs from every contributor's. A task whose runs were executed without a model binding therefore can never be accepted. When its work must be done again, the project's PM actor or a project manager or workspace operator records a clean replacement instead of rerunning the same task.

Create the replacement as an ordinary planned task in the same project (and the same milestone, if any; in the same iteration when the original has schedule dependents). Then send `POST /api/tasks/{original_id}/replacement`, `POST /api/agent/planning/tasks/{original_id}/replacement` with the usual planning command headers, or the MCP tool `agent_record_task_replacement`, with `{replacement_task_id, expected_original_version, expected_replacement_version, reason, owner_decision, base_commit_url, carried_run_ids}`:

- `owner_decision` records the owner's decision that authorizes the replacement; `reason` says why the original cannot be attributed.
- `base_commit_url` is the immutable GitHub commit the replacement is built from.
- `carried_run_ids` lists the original's runs whose commits the replacement reuses. Send an empty list for a clean rebuild.

The original must be unaccepted leaf work without live execution, and the replacement must be planned work with no attempts, assignments or acceptance. The command keeps the original with its attempts, artifacts and unknown attribution, withdraws it from delivery counts as replaced work, points its schedule and delivery dependents at the replacement, and adds the replacement to open releases that listed the original. The original's version changes; the replacement, its dependents and unrelated work keep theirs, so work already issued for them stays valid.

Only the replacement can be accepted. The original cannot be reviewed, accepted or reopened. The replacement is reviewed on its own runs plus every carried run, so a replacement that carries commits from an unattributed run stays held: verification assignment fails with `replacement_contribution_unattributed`, and acceptance is refused under any review policy. A carried run with attribution is an ordinary contributor, and its commits count as attributed in the candidate check. Under any review policy, the actor and profile that executed a carried run cannot verify the replacement. A replacement whose own work later proves unattributable can itself be replaced; runs carried from it bring along whatever it carried in turn.

`GET /api/tasks/{task_id}/replacement`, `GET /api/agent/planning/tasks/{task_id}/replacement` or `agent_get_task_replacement` returns the disposition for either task: who decided, when and why, the owner decision, the review policy at the decision and now, the original's attempts with their missing attribution, the replacement's recorded base and current submitted candidate and contributors, the carried contributions, the moved dependents and releases, and whether the deliverable is clean or held. A task that takes part in a disposition cannot be deleted. An iteration or backlog restore that would change such a task's canceled state or status, or any dependency that touches one, is refused with `restore_conflicts_with_task_replacement`; restore a snapshot taken after the replacement instead.

### Superseding work that another task already delivered

When the original's deliverable was already delivered as another task, record a supersession instead of reopening and closing the original. Send `POST /api/tasks/{original_id}/supersession` with `{successor_task_id, expected_original_version, expected_successor_version, reason}`. The project's PM actor, a project owner or manager, or a workspace operator may decide; `reason` says why the successor delivers the original's work.

The successor must be a closed or accepted leaf task in the same project that is not canceled and takes part in no other disposition. A successor in another project is refused with `replacement_scope_mismatch`, and work that is not closed with `supersession_successor_not_delivered`. The original must be leaf work without live execution that is not currently accepted (`replacement_original_accepted`); it may already be canceled.

Neither task is reopened or re-executed. The original keeps its progress, attempts and history, and its status unless it was postponed. If it was not already canceled it is withdrawn as superseded work; a cancel reason it already had stays as it was. A postponed original has nothing left to wait for: its open postponement is closed with the trigger `supersession`, returning it to planned (or to resolved, if it was postponed after resolution) before it is withdrawn, and the timeline records `postponement_closed`.

The original's schedule and delivery dependents, the reactivation requirements of open postponements that name it, and its membership of planned, building and shipped releases move to the successor. A dependent that already waits on the successor keeps one edge (`merged`), and an edge from the successor to the original is dropped (`removed`). A schedule edge cannot cross iterations, so when the successor is in another iteration a schedule dependent instead gets a delivery prerequisite on the successor (`converted`): the successor is already closed, so the ordering is met, and the dependent waits for the successor's acceptance. Moving a requirement of another project's postponed task needs manage permission on that project, as postponing it does; moving a dependent in another project needs edit permission on it. The original stays listed in its releases for audit, but as withdrawn work it no longer counts, so delivery metrics and release counts include the deliverable once, through the successor. A milestone, or a summary task, counts the successor in place of a superseded original, even when the successor belongs to another milestone. The original's version changes; the successor, the dependents and the postponed tasks keep theirs. The timeline records `task_superseded` on the original, `task_supersession_recorded` on the successor and `dependency_replaced` on each task whose dependency or requirement moved.

`GET /api/tasks/{task_id}/replacement` returns a supersession like a replacement, with `disposition: "supersession"`, `role: "successor"` for the successor, no recorded base commit, and no owner decision. Moved requirements are listed in `moved_dependencies` with kind `reactivation`. The original cannot be reviewed, accepted or reopened, and the same delete and restore protections apply. The successor cannot be canceled while it delivers a superseded task (`task_delivers_supersession`). A successor can supersede only one original.

## Canceled and superseded work in counts and lists

Canceled work keeps the status it had when it was canceled; the stored `status` never changes. So every task response also carries `displayed_state`: the stored status, or `canceled` for canceled work, or `superseded` for withdrawn work whose deliverable another task carries. A clean replacement is labelled `superseded` as well, with the replacement as its successor. For superseded work the response names the `successor_task_id` and `successor_kind` (`replacement` or `supersession`); both are null otherwise. `postponed` stays a status of its own.

Counts report withdrawn work apart. Iteration, project, milestone, release and portfolio summaries carry `canceled_tasks` and `superseded_tasks`, and `status_counts` has `canceled` and `superseded` keys. Withdrawn leaves are outside `total_tasks` and every other status count, so they are never planned, active or resolved work, and they no longer count as deferred. `GET /api/tasks/metric-matches` opens either count with `metric=canceled` or `metric=superseded`. Delivery analytics report `superseded_leaf_tasks` beside `canceled_leaf_tasks`; within one window a task is not counted as both. The agent pipeline, its review stage and the ready-task listing skip withdrawn work.

Status filters match the displayed state. `GET /api/tasks/lookup?task_status=` accepts `planned`, `active`, `resolved`, `closed`, `postponed`, `canceled` and `superseded`; a filter for a stored status no longer returns withdrawn work that kept that status. `GET /api/projects/{project_id}/tasks?status=` and the MCP tool `workspace_list_project_tasks` take the same values and then return a flat list of the matching tasks at any depth instead of the tree roots.

## Reviewing a plan import before it is applied

The iteration import routes, `POST /api/iterations/import` (a new iteration) and `POST /api/iterations/{iteration_id}/import`, write a JSON plan file in one request and need the operator key. A planner can review the exact effect of a file first, without writing anything:

- REST: `POST /api/agent/planning/iterations/{iteration_id}/import/dry-run`, or `POST /api/agent/planning/iterations/import/dry-run` for a file that creates a new iteration, with the file as the multipart field `file` and an agent key that has `planning:write`.
- MCP: `agent_preview_iteration_import` with `import_data` (the file's JSON object) and, for an existing iteration, `iteration_id`.

The caller must be able to plan work in the target iteration's project and in every project the file names, and to read every iteration the import reserves (iterations that share a team member's profile included). Otherwise the request is refused with HTTP 403, or 404 when the iteration is not visible to the caller. The caller must also be able to read every existing team member profile the import refers to, whether by `profile_id`, `owner_profile_id` or a matching name or email. A caller can read a profile when it is a workspace member, when the profile is its own, or when the profile belongs to a team member of an iteration it can read. If the caller cannot read a profile, the request is refused with HTTP 403 and `incomplete_authorized_graph`.

- An explicit id that does not exist is refused the same way, so ids reveal nothing.
- A name or email that matches no profile is not refused: the import would create a new profile, and the dry run shows it as `new-profile-1`. Whether such a name already exists in a directory the caller cannot read therefore remains observable, although the profile itself is never shown.

A `profile_id` or `owner_profile_id` that is not an integer, or a `dependencies`, `dependency_external_keys` or `vacations` field that is not a list, is refused with HTTP 422 and `import_file_invalid`. Nothing is written.

While the import runs, the dry run holds the workspace-wide planning reservation, so it is bounded. Each of these is refused with HTTP 409 before any reservation is taken:

- `import_dry_run_too_large`: the file has more than 100 tasks (children included), more than 5 levels of subtasks, more than 200 dependency references, more than 50 team members or more than 100 vacations. Review a larger plan in smaller files.
- `import_iteration_tree_too_large`: the iteration would hold more than 2,500 tasks after the import.
- `import_dry_run_busy`: another dry run is running on the same server process. Try again shortly.

A dry run that does not finish within 5 seconds is stopped, rolled back and refused with HTTP 409 and `import_dry_run_too_slow`. The caps keep typical files within this budget but do not guarantee it.

- **Large target:** a large target iteration lowers the practical file size. For example, a 100-task chained file into an iteration of about 900 tasks exceeds the budget; review such a plan in smaller files.
- **Waiting counts:** time spent waiting for the planning reservation behind another command counts toward the budget. If the reservation was busy, try again.

The dry run runs the import itself in a transaction that is always rolled back, as the operator would run it, and returns:

- `changes`: the tasks, dependencies, links (task source fields and external links), dates, team members and profiles the import creates, changes or removes, and the iteration it creates for a new-iteration file. A row the import creates has a stable reference such as `new-task-1`, `new-member-1` or `new-profile-1`, used wherever another row points at it (a parent, an assignee, a dependency); existing rows keep their ids. Changed rows list each field with its `from` and `to` values. Each entry of `dates` names a task, a date field and its old and new value.
- `summary`: counts per section.
- `expected_revisions` and `file_sha256`: the revision of every iteration the import reserves and the digest of the file's canonical JSON, as `import-context` reports them.
- `review_digest`: binds the file, those revisions and the exact change set. It is an integrity binding, not proof that anyone reviewed the changes: anyone who holds the file and can run the dry run obtains the same digest.
- `written`: always `false`.

To apply exactly what was reviewed, the operator sends the same file to the same import route with the multipart field `review_digest`. The write runs the import, compares the result with the review, and is refused, with nothing written, with HTTP 409 and one of these codes:

- `import_review_file_changed`: the file differs from the reviewed one.
- `import_review_target_changed`: an iteration the import reserves changed since the review, for example a task edited concurrently.
- `import_review_changes_differ`: the import would now make a different change set than the one reviewed.

A malformed digest is refused with HTTP 422 and `import_review_digest_invalid`. After a refusal, run the dry run again and review the new changes. A write without `review_digest` behaves as before. The write keeps its operator authority; the dry run grants no new way to write.

## Review and delivery evidence

Task lists, `GET /api/tasks/{task_id}` and the task detail return `delivery_evidence` for Implemented and closed leaf tasks. It is absent for other tasks, for canceled work, for agent credentials without task read access and in responses that do not fill it, such as assigned-work submissions and review verdicts: absent means not read here, never that nothing happened. The read uses what WorkChord already stored and calls no provider.

Each part states only its own fact, and `unknown` means WorkChord has no verified result. Details without a record are left out:

- `submission` is the newest submitted run that still delivers the task's evidence: its agent actor, assignment, run, commit and pull request. It is `null` for work a person resolved, for work returned to Active since, and once a later evidence revision did not come from that run.
- `review.state` is `unassigned`, `assigned`, `stale`, `approved`, `accepted` or `unknown`. Only a live verification assignment or a current approval counts; canceled or fulfilled assignments, the owner's advisory approvals and task events do not. `stale` means the assignment no longer covers the task or its actor may not verify, so review must be assigned again. `approved` is a current approval waiting for the delivery merge. `accepted` needs recorded acceptance; a closed task without it is `unknown`.
- `checks.state` is GitHub's check result for exactly the submitted commit, read by a refresh. `failure` means that a check failed, timed out, was cancelled or waits for an approval, also while others still run; `pending` that none failed and some run; `success` that every listed run passed or was skipped and one passed; `none` that no check ran; anything not proven reads `unknown`, such as a list longer than the one page that is read. A newer run of the same check takes over a cancelled or stale one, but a skipped run takes over nothing. `checks.counts` says how many runs ended which way. `checks.unfinished_long_ago` is `true` when checks still ran at the last read and it is more than two hours old, so they cannot be called running. `checks.observed_at` is when the refresh that stored the result read GitHub, so a later failed or older answer does not move it; `merge.observed_at` is when GitHub was last heard from about the pull request. An unmerged or pending state may have changed since.
- `merge.state` is `draft`, `open`, `closed_unmerged`, `head_changed`, `wrong_target`, `merged` or `unknown`. `merged` means the submitted pull request merged the submitted commit into the project's target branch, or into any branch when no merge rule names one. A merge of another head reads `head_changed` and keeps its `merge_commit_sha` and `observed_at`; it does not deliver the submitted commit. For work with recorded acceptance a verified merge stays `merged` in these reads when the project's target branch changes later; the merge gate, closing and reconciliation judge by the branch named today.
- `post_merge_checks` is present once the merge is verified: the checks GitHub ran for that merge commit on the target branch, as catch-up last listed their runs. Only workflow runs are listed: a check that another service reports on the merge commit is not read there, so `success` and `none` speak for the runs alone, which the task view says beside them. `not_read` means nothing was read for this merge, and `unknown` that it was read without a result or that the latest read of the pull request failed. The other states, `counts` and `unfinished_long_ago` are those of `checks`. A run list that GitHub cuts at its own limit is not the whole list, so it proves no success.
- `other_pull_requests` is how many linked pull requests besides the submitted one are not shown.
- `deployment` comes from the recorded deployments of the project. Work with a pull request is delivered by its verified merge commit, or by a later revision that a comparison with GitHub found to contain it; work without any pull request by its submitted commit. `deployment.environments` lists every environment in which a release that holds the task deployed after the merge (to the environment it names, when it names one) and some deployment held the delivery, the worst first. The newest deployment there that says something decides the `status`:
  - `deployed`: an accepted deployment holds the delivery. `later_not_compared` marks that a later accepted deployment of a new revision is not compared yet.
  - `failed` and `not_verified`: the deployment with the delivery was blocked, or had no acceptance run. A blocked or not-run attempt of a revision without it does not turn `failed` into `not_verified`.
  - `rolled_back` and `replaced`: a comparison found a later accepted revision without the merge, one that had been deployed there before or another one. A later blocked or not-run attempt changes nothing about that.
  - `unknown`, with a `reason`: an earlier revision was deployed again, or a blocked or not-run deployment, or one after an uncompared deployment, is not compared.
  Catch-up compares, for each such environment, the newest deployed revision that is not compared yet; a read compares nothing. A revision that GitHub does not know in the pull request's repository says nothing about the delivery and is asked again later. `state` is `deployed`, with `environment`, `source_revision`, `release_id`, `deployed_at` and `acceptance_decision`, only when the worst environment is deployed; otherwise it is `unknown` and those fields are absent. `own_not_compared` says that a release that holds the task deployed a revision that is not compared yet where nothing is listed.

A passed review says nothing about the merge, and a merge nothing about a deployment. Facts a link's creator typed into its metadata are never read as GitHub's. A pull request state counts once a refresh or webhook stored an observation on that link, and checks count once a refresh read them; a link whose read failed, or answered with older data, stores nothing. Observations that earlier releases recorded do not say what they stored, so after an upgrade checks read `unknown` until the next refresh, and an unmerged state until the next refresh or webhook. A verified merge still shows. A success that an earlier release stored for a full page of 100 check runs reads `unknown` until the next refresh.

`next_owner` is `worker`, `pm`, `reviewer` or `none`. For approved work whose pull request is a draft or has failing checks it is `pm`, because the approval waits for the merge, while the GitHub reconciliation view names `worker`. `last_activity_at` is the newest recorded time among the facts shown.

The task list shows these facts as one line in the task's row, under its title and on a narrow screen as the row's last line, such as `Not merged · checks running`, and the task view shows every stage with its time and links. Under the stages the task view names the largest finished waits of all rounds. Its **Still waiting** line names only what the present state of the task shows: a reviewer for submitted work without one, with no time, because the delivery-time read does not say when an assignment was canceled; the merge of a held pass, since that pass where the read gives its time; a worker for Active work, not blocked and not done by hand, with no attempt since one failed or the work was sent back; and a blocker. A reported wait without an end is not listed there. **Times incomplete** says what kept the times from being read or used; a stage without a time shows that on its own line. A pass whose merge is verified reads as accepted, awaiting closure. Words that nothing proves read as unknown; closed work whose merge commit was never read says nothing about its checks after the merge in the list. Limits: two checks of one name in different workflows cannot be told apart for the pull request; checks reported only as commit statuses are not read; a revert on the target branch and unrecorded deployments cannot be seen; and where two repositories deploy to one environment, an uncompared deployment of the other one can read as deployed until the next catch-up, or keep a task `unknown` when nobody runs one.

## External links

`POST /api/tasks/{task_id}/external-links` attaches a link to a task with a provider: `github`, `gitlab`, `figma`, `sentry`, `custom` or `agdash`. Display links must be absolute http(s) URLs without credentials, and private or loopback hosts are refused. The one exception is an `agdash` link, which names an agent session observed on one computer: it may point at a loopback host (`localhost`, `127.0.0.1` or `[::1]`), because the server never fetches display links, and it opens only on the computer that observed the session. Private network addresses stay refused for it too. Repeating an `agdash` link with the same `external_key` on the same task returns the existing link instead of adding another. An update that changes the provider or URL is checked against the resulting pair. Creating a link needs edit access to the task.

## Bounded reads and recovery

`GET /api/tasks/{task_id}/detail` returns the task with bounded parent, child and dependency context. Child and dependency pages expose `has_more` and `next_after_id`; parent context exposes its completeness. This UI projection explicitly declares that it is not complete execution context. `GET /api/tasks/lookup` supports project, iteration, backlog and text filters with deterministic ID pagination. These pages describe live data, not a fixed snapshot. Foreground work, discussion, notifications and recorded-time lists refresh the current head and at most four retained pages. Use explicit reload for older pages or changed filters. Loading errors expose retry; authentication or access loss clears private rows and actions. A write with an unknown outcome requires current-state comparison before an explicit retry.

`GET /api/tasks/review-queue` lists independently reviewable resolved work within the caller's review scope. Owner selectors use `/api/tasks/owner-options`, which returns public display information for eligible human owners.

Project backlog recovery points use the same transactional database snapshot store as iteration recovery. List them at `/api/projects/{project_id}/backlog/snapshots`. Restore with `/api/projects/{project_id}/backlog/snapshots/{snapshot_id}/restore`, supplying the complete current task-version map and a reason. Restore preserves task identity and immutable brief history while invalidating current progress and acceptance. Application snapshots do not replace a complete database backup.

Task deletion retains a durable version fence in the same transaction, including deleted subtasks. Scheduled and backlog restoration allocate versions above the saved task, current task, deletion fence and retained history, so an old editor cannot overwrite restored work. If a task was deleted before its last version was recorded, restoring its ID returns HTTP 409 with code `snapshot_version_history_unknown`. Recover that data from a complete database backup and its matching application image; an application snapshot alone cannot establish a safe version.

Moving backlog work between projects requires edit permission in both projects. The complete subtree must retain all its dependencies within the destination scope; moves that strand incoming or outgoing dependencies are rejected atomically. Project summaries include nested backlog leaves and count explicit blocks as well as unavailable prerequisites.

## Compatibility and migration

`GET /api/tasks/capabilities` reports installed domain support and backfill readiness. REST and MCP share action and capability projections. Existing task update versions remain optional on supported legacy routes while `STRICT_MUTATION_VERSIONS=false`; strict mode requires observed versions and revisions. New explicit commands require their supplied versions in either mode. A supplied stale version is rejected in both modes. Compare retained intent with current state before applying again.

The legacy `/api/triage/{triage_item_id}/convert-to-task` endpoint still requires `iteration_id`. Unscheduled conversion uses the explicit `/api/triage/{triage_item_id}/convert-to-backlog` endpoint and requires `project_id`.

### Source links on requests and tasks

Requests (triage items) and tasks share one source link policy. A source link is displayed, never fetched, and may be a public `http(s)` address, a path inside this instance such as `/tasks?project=6`, or an address of this same instance. This instance means a loopback host (`localhost`, `*.localhost`, `127.0.0.0/8`, `::1`, on any port) or the host and port of the optional `PUBLIC_BASE_URL` setting. An address of this instance is stored as its relative path, so it keeps working wherever the instance is opened. Private, link-local and reserved addresses, other schemes, protocol-relative paths and embedded credentials are refused.

- Creating or editing a request through `POST /api/triage`, `PUT /api/triage/{triage_item_id}`, the controlled web intake, the agent planning routes or the MCP tools `workspace_create_triage_item` and `workspace_update_triage_item` returns a refused link as HTTP 400 (MCP: the tool error) with the named code `intake_source_link_not_allowed`. The body carries `field` (`source_url`), a `message` and a `next_step`. The Triage page shows the same text beside the Source URL field.
- `convert-to-task` and `convert-to-backlog` (and their MCP and agent planning equivalents) never fail on the link. A link to this instance is carried to the task as a relative path; a refused link is left off the task. Either change is reported in the response under `source_link` as `{action: "rewritten" | "dropped", original, task_source_url, message}`; the field is absent when the link was carried over unchanged or there was none. The request keeps its original link.
- Requests stored before this policy that hold such a link stay readable, editable (an unchanged link is accepted as stored) and convertible.

Operators can inspect paginated backfill diagnostics at `/api/tasks/migration-diagnostics`. The migration preserves IDs and original values, and backfill completion markers allow completed rows to remain unchanged on resumption. SQLite rebuilds are transactional and verify foreign-key integrity before committing. Removing the expanded schema would lose backlog, ownership and review information; rollback requires a complete backup and the matching application image.
