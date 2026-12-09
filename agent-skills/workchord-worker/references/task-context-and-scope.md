# Task Context And Scope

Use this reference before beginning, after any conflict, and before terminal
submission.

## Validate The Complete Context

Re-fetch the selected task and timeline. Compare them with the work decision.
Require:

- exact execution assignment, actor, purpose, queue class, and assignment state;
- task ID, current version, `planned` or valid rework/recovery `active` status,
  iteration, project, milestone, assignee, priority, and schedule;
- parent chain and confirmation that the task is an executable leaf;
- every dependency ID, state, and satisfaction rule;
- readiness result with stable blocker/warning codes;
- current claim owner, claim expiry/fence summary, and run summary;
- reviewer/verifier, expected evidence, source links, and relevant timeline
  decisions.

Stop when the task and decision disagree. Never repair the disagreement by
editing planning fields.

## Require An Executable Brief

Use `context.task.brief` whenever it exists (`brief_source: canonical`). Its
`goal`, `context`, `scope`, `exclusions`, `artifact_expectations`, `verification`,
and ordered `acceptance_criteria` are authoritative. `task_brief` is a legacy
Markdown projection; it can disagree with the canonical brief. Use it only
when the typed brief is absent. Never derive criterion identities from text,
checkboxes, list positions, or the legacy description.

Retain each criterion's exact `id`, `revision`, `text`, and `verification`,
along with `task.version`, `brief_revision`, and `artifact_revision`. Treat
`task.progress` as current execution evidence only when its revision bindings
match the current brief and artifact. Historical progress is evidence of an
earlier attempt, not proof that the current criteria are complete.

Require these sections or equivalent typed fields:

| Section (typed field) | Worker question |
| --- | --- |
| Goal (`goal`) | What observable outcome must exist, and why? |
| Context (`context`) | Which files, records, decisions, and evidence apply? |
| Scope (`scope`) | What changes or investigation belong here? |
| Out of scope (`exclusions`) | Which adjacent work must be reported instead? |
| Constraints and risks (headed paragraph in `context`) | Which compatibility, security, migration, rollout, timing, or access limits apply? |
| Expected artifacts (`artifact_expectations`) | Which files, records, artifacts, or decisions must exist? |
| Acceptance criteria (`acceptance_criteria`) | Which independently checkable statements define success, and how is each checked? |
| Verification approach (`verification`) | Which commands, checks, reviewer steps, and evidence are required? |
| Dependencies and inputs (dependency links and `context`) | Which predecessor states or external inputs are required? |
| Handoff and escalation (headed paragraph in `context`; `brief.routing` when present) | Who reviews, and what requires PM/human input? Read the first rung, escalation ladder and reviewer from `brief.routing` when it is present; the Routing section of the description is rendered from it. |

Do not begin if an omission can change implementation scope, safety, or the
meaning of success. Emit or return exact missing-context reasons and request PM
clarification. Description length, labels, and capability matches alone do not
make a task executable.

## Respect Readiness

Require `start_ready` for normal autonomous work. Confirm that:

- the definition remains complete;
- scheduled dates exist, and `not_before` and any earliest-start date are due
  according to server time;
- hard dependencies satisfy the advertised policy;
- the task is not deferred;
- this actor has the queued execution assignment;
- no foreign live claim/run exists.

A prerequisite that is accepted and awaiting its merge (an agent reviewer's
non-closing approval of its current candidate) satisfies a hard dependency for
the start, including a delivery prerequisite without a target branch. Branch
from the prerequisite's approved head. A person's or an operator's approval
(`merge_approval.approver_kind` is `person` or `operator`) does not: the task
starts once the merge is verified and the prerequisite is closed. The start is recorded, and your task is
accepted only after every prerequisite closed. When the board shows
"Prerequisite acceptance changed", the approval you started on was withdrawn or
replaced: rebase on the prerequisite's current candidate before you submit.
Iterations that require merged prerequisites still wait for the merge.

The readiness block names the stage of work that is past planning. `stage` is
`planned`, `active`, `in_review`, `waiting_on_merge`, `done`, `canceled` or
`postponed`. For `active`, `in_review`, `waiting_on_merge`, `done` and
`canceled`, `stage_reason` says where the task is, the `status` criterion adds no blocker and
`start_ready` stays `false`. A short or empty `blocker_codes` never permits a start; only
`start_ready` and the work decision do.

When the complete context reports `started: true`, your accepted assignment's run is already active. Its selection and claim gates were settled when you began, so `start_ready` is `false` and the blocker list shows only drift that stops the run (`task_deferred`, `assignment_task_version_stale`). Do not begin again. Continue the run: renew, record evidence, and submit. `started` changes only what the context displays; begin, renew, and submit gates are unchanged.

For assigned rework or recovery, require an `active` task with rejection or
recovery evidence, no current execution owner, and a fresh exact assignment.
Do not force it through the normal planned-ready list. Read the latest review's
`criteria` packet, whether an agent reviewer or a person wrote it: each entry
names a criterion `id` and `revision`, a `result` of `pass`, `fail`, or
`not_checked`, and a `note`. Fix every `fail`, and check `not_checked` criteria
again before you submit.

When the work decision is `wait`, read its blocker codes before you report:

| Blocker code | Means | Your action |
| --- | --- | --- |
| `schedule_missing` | The task has no calculated dates, usually because it has no assignee or no effort. | Start nothing. Report the code and the task to the PM. |
| `not_before_future` | The assignment's not-before time has not arrived. | Wait until that time. |
| `min_start_future` | The task has an earliest-start date that has not arrived. | Wait until that date. |
| `iteration_not_started` | The iteration has not begun. | Wait; report it when you have no other work. |
| `dependency_<id>_unresolved` | A predecessor is not Implemented yet. | Wait; never start the predecessor yourself. |
| `assignment_task_version_stale` | The task changed after it was assigned to you. | Start nothing. Report the code to the PM, who assigns it again. |
| `owner_approval_required` | A prerequisite's brief waits for the owner's approval, and none is recorded. Only the PM or an operator records it. | Start nothing and do not work around it. Report the code and the task to the PM. |
| `scheduled_start_future` | An older server holds the task until its calculated start date. | Start nothing. Wait; report it when you have no other work. |

Never ask for dates to be written by hand and never write them.

When the server advertises `schedule-follows-actuals-v1`, the decision is
`start_assigned` as soon as the task's dependencies are done, even when its
calculated start date is later than today. Begin it. The server sets its start
date to today and moves the planned work behind it; when you submit, it sets
the end date to today and moves the next work up. The dates you read in the
complete context before you begin can therefore differ from the dates in the
begin receipt. Use the receipt.

## Report Plan Gaps Without Repairing Them

A task that reaches you should already be fully planned. Read these values from
the complete context and compare them with your own profile binding from the
capability response:

| Read | A complete plan shows | Gap to report |
| --- | --- | --- |
| `task.assignee` | The capacity row of your own profile | No assignee, or a row of another profile |
| `assignment.team_member_id` | The same row as the task's assignee | A different row, or none |
| `task.start_date`, `task.end_date` | Calculated dates | Missing dates on work the server let you begin, such as rework |
| `assignment.reviewer_profile_id` | A profile other than yours | None, or your own profile |
| `task.milestone` | The milestone the task belongs to, when its project has milestones | None while sibling tasks have one |

The work decision stays authoritative. A gap in this table is not a reason to
refuse `start_assigned` or `resume`, and it is never yours to repair.

1. Begin or resume as the decision says.
2. Report every gap once, in your first `agent.checkpoint` task event of the
   run. Add a `plan_gaps` list to its payload, one short sentence per gap, for
   example "Task has no assignee; I am working on it as agent 12."
3. Do not repeat the report on later events, and do not mark the task Blocked
   for a plan gap.
4. Name the same gaps in your submit summary when they still hold, so the
   reviewer and the PM see them beside the evidence.

Report as a blocker, not as a plan gap, anything that changes scope, safety, or
the meaning of success.

## Preserve PM-Owned Fields

Do not change any of these as an execution worker:

- goal, scope, exclusions, acceptance criteria, priority, effort, or labels;
- project, milestone, iteration, parent, dependency graph, or assignee;
- agent assignment, queue class/rank, schedule, constraints, reviewer, or
  deferral state.

Use only worker lifecycle operations, bounded task/run events, evidence and
artifact attachment, and the allowed worker status transitions. Do not
transition `resolved -> closed`.

If execution proves the plan invalid, stop or continue only the unquestionably
safe in-scope portion. Record a blocker or discovery; let the PM re-plan.

## Handle Discoveries Without Scope Creep

For a real out-of-scope issue:

1. Check the current task and any Triage items already returned in authorized
   context for an obvious duplicate. If the connected MCP surface permits the
   normal `workspace_list_triage_items` read, a narrow title/source search is
   allowed; absence of a broad search surface does not authorize a browser
   session or speculative endpoint.
2. Create a Triage item only when worker policy permits it and the actor has
   `triage:write`. Prefer `POST /api/agent/discoveries` or
   `agent_report_discovery`, which validates the accepted assignment, current
   task version, running run, and live claim/fence in one attributable action.
3. Include a concise problem statement, evidence, impact, proposed urgency,
   current task ID, assignment ID, and run/trace correlation in structured
   metadata. Include no secrets or raw large logs. When you file through
   `workspace_create_triage_item` or `POST /api/agent/planning/triage` instead,
   always send `project_hint_id`, at least one `labels` entry from the existing
   vocabulary (`workspace_list_labels` or `GET /api/labels`), `priority_hint` (1 to
   10) and `source` (the run that produced it), plus `assignee_hint` and
   `iteration_hint_id` when known. A refusal lists the valid projects and labels.
4. Use a deterministic idempotency key for the logical discovery and preserve
   the returned Triage ID; link the discovery to the current task/source when
   the server supports it.
5. Emit a small discovery event containing the Triage ID.
6. Continue only if the discovery is non-blocking and the current acceptance
   criteria remain valid; otherwise report a blocker and stop safely.

Do not convert the discovery to a task, assign it, reorder it, or absorb it into
the current work. Those are PM decisions.

## Check Interface Changes

- Run the frontend suite with the project's documented test command. Rerun a
  failing file alone before you report a failure, and report both runs.
- To check an admin-only screen, use a disposable seeded workspace when the
  project provides one (for the WorkChord repository see `AGENTS.md`) and open
  its admin screens there. In the WorkChord demo workspace the browser turns
  admin with the one-time local admin code its start script prints, not with a
  published admin key; the published demo key serves scripts and API calls
  only. Never enter a shared or production server's admin key or code in a
  page.
- To check or screenshot an admin screen of a real workspace, ask an owner to
  grant your actor `admin:read`, then `POST /api/auth/agent-admin-session` with
  your `X-Agent-API-Key` and load the returned `workchord_session` cookie (path
  `/api`) into your browser, or call the route by a same-origin fetch from a page
  of the workspace. Confirm the "Read-only admin view (agent)" banner before a
  screenshot. The session lasts 30 minutes, is never renewed and can only read;
  sign out with `POST /api/auth/logout` when done. Send that session cookie on
  its own: a request that carries it together with your agent key or another
  credential is refused with `401 conflicting_credentials`.
- A surface hidden behind admin access renders `data-testid="admin-locked-surface"`
  with a `data-surface` name and an "is hidden" heading. Report it as locked, not
  as missing.
- Record the states you looked at in the task evidence.
- When your runtime cannot save or attach a screenshot, report the rendered
  check in writing, per criterion: the steps you took (address, actions, data
  used), the page text or accessibility tree of the part the criterion is
  about, the computed style values it depends on (for example a width, color
  or font size read from the page), and the result you observed for each width
  and each language you checked. A reviewer can repeat these steps; that
  record is the evidence. Never claim a screenshot you could not save.

## Prepare Final Evidence

Before success, map every acceptance criterion to:

- the resulting artifact or observable behavior;
- the exact verification command/check and result;
- any remaining limitation or risk;
- durable commit, pull request, report, or log link where relevant, and a
  screenshot when your runtime can save one.

Keep evidence concise and reproducible. Store large outputs in the designated
artifact system and link them. Re-fetch context after verification; do not
submit against a stale task, assignment, claim, or run.

For canonical success, include `criterion_progress` in the typed submit body:
one entry per current criterion with `criterion_id`, `criterion_revision`,
`state: completed`, and non-empty `evidence`. Include durable artifact URLs in
`artifact_links`. Send the current `expected_task_version` and the exact
assignment/run/claim-generation tuple. Submit records implementation evidence;
independent review records acceptance. A stale criterion revision or changed
scope requires recovery and a fresh assignment, not relabeling old evidence.
