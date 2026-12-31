# Intake, Planning, and Task Briefs

Use this reference to move uncertain requests through Triage and turn accepted outcomes into independently executable leaf tasks.

## Contents

- [Run Triage](#run-triage)
- [Report a system defect](#report-a-system-defect)
- [Choose a disposition](#choose-a-disposition)
- [Decompose accepted work](#decompose-accepted-work)
- [Write the complete task brief](#write-the-complete-task-brief)
- [Assess difficulty and routing requirements](#assess-difficulty-and-routing-requirements)
- [Check definition and start readiness](#check-definition-and-start-readiness)
- [Record an owner's approval](#record-an-owners-approval)
- [Complete phase contracts](#complete-phase-contracts)

## Run Triage

1. Create or read the Triage item with title, description, source, source URL, external key, project or iteration hints, priority hint, labels, and safe metadata.
2. Read request-source links and duplicate suggestions before creating a second record.
3. Treat duplicate and classification suggestions as advisory. Inspect evidence, score, confidence, rationale, unmatched labels, and proposed project or assignee.
4. Request a transient task draft only after reading the source. Verify every grounded fact, warning, open question, risk, and ungrounded suggestion.
5. Ask for clarification when a decision-changing fact is missing. Update the item with the question and available context; keep it `new` or snooze it until a defined follow-up time.
6. Record one explicit disposition.
7. Before a release, decide every open item, as the first step of [Close a
   release](verification-rework-and-recovery.md#close-a-release) says.

When you file an item (`workspace_create_triage_item` or `POST /api/agent/planning/triage`),
always send `project_hint_id`, at least one `labels` entry from the existing
vocabulary (`workspace_list_labels` or `GET /api/labels`), `priority_hint` (1 to
10) and `source` (the run or review that produced it). Send `assignee_hint` and
`iteration_hint_id` when you know them. A refusal names every missing field and
lists the valid projects and labels; correct the request instead of resending it.
Imported, mirrored and discovery items are accepted without these fields. To
find them all, list with `needs_details=true`
(`workspace_list_triage_items(needs_details=true)` or
`GET /api/triage?needs_details=true`). It returns only open items (new,
accepted and snoozed) that lack a project, a non-blank label or a priority.
The filter applies before `limit` and `offset`, so page with `offset` until a
page comes back empty. Add `active=false` to include snoozed items that are not
due yet. With the default `active=true` the list keeps only new, accepted and due snoozed items; `needs_details=false` returns every other item of that list, and with `active=false` closed ones too.
Each item's `missing_details` names what to complete before a disposition.
To list items by label, the server filters for you: repeat the `label` query
parameter of `GET /api/triage`, or pass `labels` to `workspace_list_triage_items`.
An item must hold every label named, compared exactly, and the filter applies
before `limit` and `offset`.

Do not invent a `clarify` status. Use an update plus `new`, or use `snoozed` with a follow-up time and reason.

Do not use a universal duplicate-score threshold. Scores are advisory and may
change with the classifier. Mark a duplicate only after the PM confirms that
the candidate owns the same requested outcome and that preserving the source
link will not lose distinct acceptance, ownership, or timing information. For
partial overlap, keep separate items and link the shared source/context, or
decompose them under an explicit common parent after acceptance. Never silently
merge distinct outcomes or discard the non-overlapping portion.

## Report a System Defect

Create this Triage item the moment the PM observes WorkChord itself
faulting during an otherwise normal read or mutation: a response that
contradicts its documented or advertised contract, a data or invariant
inconsistency across re-reads, a crash, or a defect in a tool/endpoint
separate from the caller's own input or a known supervised-v0 gap. This is
distinct from [Triage Discoveries](verification-rework-and-recovery.md#triage-discoveries),
which routes a worker's business-domain findings; a self-observed system
defect follows the same intake mechanics below.

1. Label it `bug` plus the `agent` source label so it is distinguishable
   from a business intake request in the same queue, and send the other
   required fields in [Run Triage](#run-triage).
2. Title it with the faulting operation. Describe the exact endpoint or
   tool, the request sent, the expected versus observed response or state,
   and minimal reproduction steps.
3. Preserve any trace ID, correlation ID, run ID, or timestamp already in
   hand. Never fetch or paste credentials, private keys, or full raw logs to
   document it.
4. Set the source to `agent-observed-defect`, which people can filter on in
   Triage as "WorkChord defect reported by an agent", and a priority hint from actual user or data
   impact, not investigative convenience.
5. Link the source task, assignment, or run the defect surfaced in when one
   exists; do not block that unrelated object's own disposition on this new
   item.
6. Route it through the normal disposition flow in
   [Choose a Disposition](#choose-a-disposition); a defect report earns no
   special-cased lifecycle.

## Choose a Disposition

Use the six disposition names people see in Triage; the generated "Triage dispositions" table in [workflow-and-names.md](workflow-and-names.md) lists them.

| Disposition | Apply when | Required evidence |
| --- | --- | --- |
| Accept | The problem is understood and should enter planning, but task conversion is not yet ready or is intentionally separate | Outcome, owner, priority rationale, remaining planning step |
| Convert | A real iteration and complete executable task payload are known, or a later release takes the work from the project backlog | Selected iteration/project, task brief, effort, dependencies, labels, capacity owner |
| Decline | The request should not be pursued | Reason and accountable decision owner |
| Snooze | A known date or input should trigger reconsideration | `snoozed_until`, reason, expected input |
| Mark duplicate | An existing Triage item or task owns the outcome | Exactly one duplicate target and optional source-link action |
| Ask for clarification | A missing fact changes scope, value, acceptance, access, or routing | Question, requester/owner, next review time; snooze until that time with the question as the reason, as people do with Ask for clarification |

Before conversion into an iteration:

- Confirm the target iteration exists and is plannable.
- Match the task project to a project-scoped iteration.
- Set `project_id` explicitly, including explicit null, when converting into an unscoped iteration and a hint would otherwise be ambiguous.
- Use an `assignee_id` from the selected iteration only.
- Use dependencies from the same iteration.
- Preserve the intake source, external key, source URL, and request-source links.
- Treat a second conversion conflict as success only after refetching and confirming the existing converted task is the intended one.

## Decompose Accepted Work

1. Keep a parent task only for roll-up when several deliverables share one accepted outcome.
2. Create leaf tasks that one worker can complete and one verifier can evaluate.
3. Separate work when ownership, capability, dependency, risk, context breadth,
   artifact, access boundary, model/tool requirement, or verification method
   differs. Assess and route executable leaves, not a mixed-capability parent.
4. Add dependencies only for real predecessor constraints. Confirm the dependency graph has no self-edge, duplicate edge, cycle, or cross-iteration edge before mutation.
5. Set priority from `1` to `10`, where `1` is highest. Do not use priority as a hidden queue rank.
6. Set positive effort and distinguish effort from [elapsed schedule time](assignment-scheduling-and-delivery-control.md#forecast-elapsed-time).
7. Set project and milestone consistently; never attach a milestone from another project. Record an intermediate outcome as a milestone record and set `milestone_id` on its tasks. A `milestone:*` label or an ID prefix in the title is not a milestone: people cannot group Gantt by it, and it carries no target date.

8. Add the governed `agent` source label plus at least one active capability label, such as `cap:code`, `cap:test`, `cap:docs`, or `cap:research`, for agent-dispatched work.
9. Mark optional or deferred work explicitly and record the reconsideration trigger for deferral.
10. Leave schedule dates to the scheduling flow; use minimum start and maximum end constraints only when they are real. Never send `start_date` or `end_date` to make a task count as scheduled or ready to start.
11. Set `assignee_id` when you create the leaf, to a capacity row of the same iteration. For agent work, use the row of the profile the executing agent is bound to.
12. Keep the source plan's own task ID in `external_key`, and record order as `depends_on` with WorkChord task IDs. Create predecessors first.

When the accepted work is a whole plan from outside WorkChord, follow [plan-mapping-and-roadmap.md](plan-mapping-and-roadmap.md): it maps each plan concept to a record and gives the load order.

For stable PM automation, create and revise these tasks with
`agent_create_planning_task` and `agent_patch_planning_task`, or their matching
agent-planning REST routes. Supply the required idempotency key, rationale, and
correlation ID. The older `agent_create_task` and `agent_patch_task` names are
supervised-v0 compatibility primitives, not the audited decomposition contract.

## Write the Complete Task Brief

Write the brief into the task's typed `brief` object (feature
`canonical-task-brief-v1`) on planning create and patch, not into the
description. People edit the same fields in the WorkChord task view, workers
and reviewers treat them as authoritative, and readiness evaluates them. A
brief written only into the description stays a legacy Markdown projection:
it has no criterion IDs to record evidence against, and readiness falls back
to a keyword check.

| Typed field | Shown to people as | Put here |
| --- | --- | --- |
| `goal` | Goal | The observable outcome and why it matters. |
| `context` | Context | Request, files or records, prior decisions, known evidence, and the headed paragraphs below. |
| `scope` | Scope | The changes or investigation that belong to this task. |
| `exclusions` | Out of scope | Adjacent work the worker must report instead of absorbing. |
| `acceptance_criteria[]` | Acceptance criteria | One independently checkable statement per item in `text`, with how to check it in `verification`. |
| `verification` | Verification approach | Commands, checks, reviewer expectations, and required evidence across criteria. |
| `artifact_expectations` | Expected artifacts | Files, records, artifacts, or decisions that must exist. |

Put these sections at the end of `context` as headed paragraphs, because they
have no typed field of their own:

```markdown
### Constraints and risks
Compatibility, security, migration, rollout, timing, and access limits.

### Difficulty and routing requirements
The five governed axes, derived band, confidence, governed reason codes,
minimum skill levels, provider-neutral model/tool/data-policy minimums, review
mode, and assessment rationale. Use a typed live assessment when advertised;
otherwise label this as supervised planning evidence rather than a
model-aware selection.

### Dependencies and inputs
External inputs and the state that satisfies each one. Name each service,
database, device or browser that the work writes to or needs to itself, so that
parallel work can be separated. Record predecessor
tasks as real dependency links, not only as prose. When parallel branches will
add database migrations, assign each branch its revision number when you plan
it, so the chain has one order. Hand out these numbers once for the whole
release, across all of its batches, not separately inside each batch, so two
batches never take the same number.

### Handoff and escalation
The reviewer and the conditions requiring PM or human input.
```

Record the first model rung, the escalation ladder and the reviewer in `brief.routing`, not only in this section's text; the server renders the brief's Routing section from it. See [Choose the assignee of each task](plan-mapping-and-roadmap.md#choose-the-assignee-of-each-task).

Let the server assign criterion `id` and `revision`; keep them when you patch
an existing criterion so recorded evidence stays bound to it. Changing a
criterion's meaning creates a new revision, and evidence for the old revision
cannot support acceptance. When an existing task has only a legacy
description, write its typed brief with `agent_patch_planning_task` (or the
matching planning REST route) and check every field against the original text
before relying on it.

Preserve concrete source links and verification commands.

Ask only for evidence the assignee can produce and the reviewer can open. Check
the assignee's tools and credentials before you name a kind of evidence: an
agent browser can show a page but often cannot save or attach a screenshot, so
a criterion that demands a screenshot from such an agent can never be met. For
a rendered check by an agent, require a written record instead: the steps
taken (address, actions, data), the page text or accessibility tree of the
part that matters, the computed style values the criterion depends on, and the
observed result for each width and each language the criterion names. Ask for
a screenshot only from an assignee whose tools can save one, and name where it
goes.

Reject vague phrases such as “make it work,” “update as needed,” or “test everything.” Name paths, behavioral boundaries, compatible versions, expected outputs, and the minimum sufficient evidence whenever they are knowable.

Never place credentials, private keys, secret values, or inaccessible personal context in the brief.

## Assess Difficulty and Routing Requirements

Do this after the leaf brief is definition-ready and before exact candidate
selection. Difficulty is not priority, effort, elapsed time, or business value.
Score the work that one actor will execute, not the size of its parent outcome.

### Score the five axes

| Axis | `1` | `2` | `3` |
| --- | --- | --- | --- |
| Reasoning/novelty | Known local pattern | Normal implementation or debugging | Novel architecture or deep synthesis |
| Ambiguity | Fully specified | Bounded judgment remains | Conflicting or materially incomplete direction |
| Context breadth | One local boundary | Several modules or sources | Repository-wide, cross-repository, or long-context synthesis |
| Risk/blast radius | Reversible and isolated | Moderate compatibility or data impact | Security, auth, migration, concurrency, production, or irreversible impact |
| Verification burden | One deterministic check | Several integration checks | Specialist, adversarial, or independent evidence required |

Derive the band without averaging:

- use `routine` only when every axis is `1` and no governed reason code forces
  escalation;
- use `standard` when no axis is `3` but one or more axes is `2`;
- use `advanced` when any decisive axis is `3` or a live governed reason code
  requires escalation.

High risk or ambiguity cannot be diluted by small effort. A large quantity of
repetitive local work can remain routine only after decomposition makes each
leaf bounded, low-risk, and independently checkable.

### Record the routing envelope

Read the live capability handshake, model catalog, exact actor roster, reusable
profiles and skills, capacity, workload, vacations, queue state, and active
actor-model bindings. Record:

- current task ID/version and routing policy version;
- five axis values and derived band;
- confidence from `0..1`, with the evidence gap behind any value below full
  confidence;
- only reason codes and precise skill keys recognized by the live routing
  policy, plus minimum skill levels from `1..5`;
- minimum reasoning and context tiers plus required modality, tool, and
  data-policy labels;
- review mode `none`, `standard`, `independent`, or
  `specialist-independent`; risk `3` always requires an independent mode;
- concise rationale tied to task evidence, not a provider/model reputation.

Never infer capability from a raw model name, provider brand, cost tier, profile
prose, or historical popularity. Never invent an unsupported reason code,
skill mapping, binding, or tier. Low confidence is a reason to clarify,
decompose, defer, or obtain supervised judgment; it is not permission to lower
a hard minimum.

When `model-aware-routing-v1` and its assessment operations are advertised,
read the current state and bounded immutable history first. If the current task
version has no assessment, create exactly one typed assessment with that
version, idempotency key, rationale, and correlation ID; then re-read both
surfaces. A second assessment for the same task/policy version is a conflict,
not a revision mechanism. If requirements change, update the authoritative
task brief through the audited planning contract, accept the resulting task
version, and create a new assessment for that version. Any later task mutation
makes the prior assessment stale. When the feature, live catalog, roster, or
required metadata is absent, stop automated model-aware selection and use
explicitly labeled supervised compatibility routing. The durable assigned-work
lifecycle may still be used if its own feature set remains complete.

### Check representative cases

| Case | Axes `(reasoning, ambiguity, context, risk, verification)` | Intended result |
| --- | --- | --- |
| Known one-file text correction with one exact check | `(1, 1, 1, 1, 1)` | `routine` |
| Normal multi-module feature with bounded decisions and integration tests | `(2, 2, 2, 2, 2)` | `standard` |
| Novel cross-repository migration requiring adversarial review | `(3, 2, 3, 3, 3)` | `advanced`, specialist-independent review |
| Small authentication permission change | `(1, 1, 1, 3, 3)` | `advanced`; small effort does not lower risk |
| Large repetitive rename split into local, reversible, exactly checked leaves | `(1, 1, 1, 1, 1)` per leaf | `routine` per leaf; total volume remains effort/scheduling data |

## Check Definition and Start Readiness

### Definition-ready

Require all of these before routing or scheduling:

- Use a leaf task in a real iteration.
- Complete every typed brief field and every headed `context` section, or explicitly state “none” with rationale.
- Link the correct project and optional milestone.
- Set positive effort and priority.
- Set a valid same-iteration dependency graph.
- Add `agent` plus at least one active governed capability label for agent work.
- Set an assignee from the iteration's capacity rows. When the choice is still open, record the exact recommendation decision required and treat the task as unfinished planning: it cannot be scheduled.
- Resolve all open questions that could change scope.
- Set constraints that make the work schedulable.
- Name expected artifacts, verification evidence, reviewer, and escalation conditions.
- Require only evidence the assignee can produce and the reviewer can open; for
  an agent's rendered check, name the page text or accessibility tree, the
  computed values, the steps taken, and the observed result per width and
  language, instead of a screenshot, unless the assignee can save one.
- For model-aware routing, persist a current assessment for the exact task
  version; otherwise record that selection will remain supervised and cannot be
  described as model-aware.

The server's definition-ready check reads the typed brief (goal, scope, acceptance criteria, and verification) and falls back to a description keyword check only for legacy tasks. Treat either as a minimum signal, not proof of this contract.

### Start-ready

Require definition readiness to remain true, then require:

- scheduled start and end dates;
- completed hard dependencies;
- no deferral;
- no conflicting live claim or run;
- `planned` status for normal work;
- an exact due execution assignment in assigned-work v1, or one explicit PM-to-worker task handoff in supervised v0;
- rejection or recovery evidence plus an explicit owner for active rework/recovery.

Re-read `agent_readiness.criteria`, blockers, warnings, task version, schedule, dependencies, claim, and assignment immediately before dispatch.

Readiness also names the stage of work that is past planning. `agent_readiness.stage` is `planned`, `active`, `in_review`, `waiting_on_merge`, `done`, `canceled` or `postponed`; it reads `waiting_on_merge` for accepted work that only awaits its merge. For `active`, `in_review`, `waiting_on_merge`, `done` and `canceled`, `stage_reason` says where the task is. The `status` criterion is still listed as not met, but it adds no blocker (other failed criteria, such as `claim`, are still listed), and `start_ready` and `is_ready` stay `false`. Never read a short or empty `blocker_codes` as permission to start; only `start_ready` allows that. Planned and postponed tasks keep their blockers as before.

## Check the briefs before dispatch

Readiness says a brief is complete, not that it is right. Before you dispatch a
set of tasks, such as the subtasks of a batch or the tasks of an iteration, read
their briefs together against the base commit the work starts from, and make
these five checks:

1. **Criteria and scope agree.** Every acceptance criterion can be met inside
   the scope, nothing in scope is excluded elsewhere, and no two briefs claim
   the same change.
2. **Everything named exists.** Every screen, route, file, section, field and
   command a brief names exists at the base commit, under that name. Correct a
   pointer that moved; rewrite a brief whose subject is gone.
3. **The outcome is not already true.** Check that the work is still to be
   done at the base commit. When the outcome is already true, do not dispatch
   it as implementation work: when another task delivered it, record a
   supersession, as in [Supersede work another task already
   delivered](verification-rework-and-recovery.md#supersede-work-another-task-already-delivered);
   otherwise say in the brief that the task is a verification of the current
   state. A worker who finds the outcome true submits "already true, verified".
4. **Each dependency is needed.** Keep a dependency only when the dependent
   task needs the other's result for its work, or for the merge order of files
   both change. Remove the others, so work is not held back for nothing.
5. **Every instruction can be followed with the assignee's credentials.** Each
   step the brief asks for is something the assignee's key, scopes and tools
   allow: an agent cannot post task comments, use the admin key, or save a
   screenshot when its runtime cannot. Move such a step to the person or
   coordinator who can do it, and name them in the brief.

Fix a brief that fails a check before dispatch, and re-read readiness after the
patch.

Ask for the cases before the build: in the assignment's `reason`, ask the worker to
list the states and how they are reached, the differences from the base, extreme
input and the growth of reads, with expected results, and to keep the list in its
evidence as `cases`. Your reading of the diff later does not replace it. For a task
with many cases, have someone who will not review the result read the list before
the build.
A remark that calls itself not blocking but names a gap in a criterion is not
[optional hardening](verification-rework-and-recovery.md#classify-each-finding):
have the gap closed before the submission.

## Record an Owner's Approval

An owner sometimes approves a design or a decision outside WorkChord. Agent keys
cannot post task comments, so record the approval on the task. A workspace
operator or the project's PM agent records it, on the owner's instruction; a
worker or verifier agent may not. The
[safe list](assignment-scheduling-and-delivery-control.md#changes-that-make-issued-work-stale)
has this record only for a new task of its own: otherwise make it before you dispatch, or
once the affected runs have submitted and their reviews are recorded.

1. Read the task and its current `brief_revision` and `artifact_revision`.
   Record on leaf work, not on a summary.
2. Send `POST /api/tasks/{task_id}/approvals` (MCP `agent_record_owner_approval`
   with `task_id`, `payload` and `reason`). Give the reason in the
   `X-Command-Reason` header or as `reason` in the body. A header reason with
   characters outside Latin-1 (Russian, for example) goes as `utf-8''` followed by its percent-encoded
   UTF-8 bytes; either way it must be one line of printable text, or it is
   refused with `400 command_reason_malformed`. The payload names
   `approver_name` (or `approver_principal_id`), the task's current
   `brief_revision` and `artifact_revision`, and optionally `approved_on` (never
   in the future) and `note`. A stale revision is refused with
   `approval_revision_stale`: read the task again and confirm the owner approved
   its current state. The record says that you recorded it on the owner's
   instruction.
3. The record is advisory. It never resolves, closes or accepts work, and it is
   never a review. Never use it in place of the independent verifier.
4. To make dependants wait for an approval, set `owner_approval_gate: true` in
   the gate task's brief. A dependant then refuses to start with
   `owner_approval_required`, in every start route, until an approval is
   recorded. Without the flag the approval is advisory only. Setting it edits
   the brief, which can [stop issued work](assignment-scheduling-and-delivery-control.md#changes-that-make-issued-work-stale).
5. Read `GET /api/tasks/{task_id}/approvals` (MCP `agent_get_task_approvals`).
   `approvals` lists the records newest first, each with `current` (recorded at
   the task's present revisions), and `waiting_on` lists the gates the task waits
   on. Detect support with the server feature `recorded-owner-approvals-v1`.

## Complete Phase Contracts

### Phase 4: Triage intake

**Preconditions**

- Preserve the originating request and requester-visible evidence.
- Avoid assuming that a Triage hint is an accepted planning decision.

**Required reads**

- Read the item, request-source links, duplicate suggestions, classifications, governed labels, candidate projects/iterations, and any prior converted task.

**Allowed mutations**

- Update intake metadata; accept, decline, snooze, mark duplicate, classify, draft, or convert through explicit lifecycle actions.
- Link sources without copying secret content.

**Exit and postcondition checks**

- Re-read the item and confirm exactly one recorded disposition.
- After conversion, re-read both the `converted` item and its planned task with preserved source context.

**Evidence and stop rules**

- Record disposition reason, source, duplicate decision, confidence limits, chosen hierarchy, and next owner.
- Stop when source evidence is unavailable, duplicate ownership is unresolved, or conversion into an iteration lacks a real one and an executable brief.

### Phase 5: Define executable work

**Preconditions**

- Confirm accepted outcome, project boundary, iteration, and available team context.

**Required reads**

- Read templates, labels, existing task tree, dependencies, project/milestone,
  iteration team, source links, relevant prior decisions, and—when advertised—
  the live routing policy, model catalog, actor roster, and active bindings.

**Allowed mutations**

- Create or update task hierarchy, description, effort, priority, capacity
  assignee, project, milestone, dependencies, labels, flags, constraints, and a
  current typed routing assessment when supported.
- Use optimistic task versions where supported.

**Exit and postcondition checks**

- Re-read each leaf task and its readiness criteria.
- Confirm the brief, links, dependency graph, capacity ownership, definition-ready
  result, and current assessment or explicit supervised-routing fallback.
- After a bulk create or import, read `plan-readiness` once for the whole
  iteration. Record `task_count`, `tasks_without_assignee`,
  `tasks_without_effort`, and each checkpoint state; a nonzero count is open
  planning work, not a detail for later dispatch.

**Evidence and stop rules**

- Record decomposition rationale, dependency reasons, estimate basis, five-axis
  assessment, required capability envelope, confidence, verifier mode, and exact
  blockers.
- Stop on a cycle, cross-iteration dependency, ambiguous scope, missing acceptance evidence, or stale task version.
