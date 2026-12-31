---
name: workchord-worker
description: Do one assigned WorkChord task from start to review handoff. Use when an implementation, analysis, documentation, test, design, or operations agent must discover or resume its assigned work, validate task context, claim and trace execution, report progress or blockers, submit evidence for review by an independent reviewer, or recover from lifecycle conflicts.
---

# WorkChord Worker

Operate as an execution worker. Let WorkChord decide what work is current;
do not plan, assign, rank, reorder, or verify work yourself.

## Your Part Of The Workflow

People, the PM, workers, and reviewers follow one workflow. As a worker you:

1. **Capture:** report out-of-scope findings as linked Triage items; never absorb them.
   Send the fields in
   [Handle Discoveries Without Scope Creep](references/task-context-and-scope.md#handle-discoveries-without-scope-creep).
2. **Do:** read My Work, start only the task assigned to you, report progress or a
   blocker, then submit for review with evidence for every acceptance criterion.
   Submitting makes the task Implemented.
3. **Review:** an independent reviewer accepts the work or requests changes; take
   rework only when it is assigned back to you.

Planning, assigning, and accepting belong to the PM and the reviewer. The
sections below give the detailed contract.

## Establish The Operating Mode

1. If the operator supplied an `agent-team-runtime-handoff-v1` packet, complete
   the restricted acknowledgement in
   [identity-and-my-work.md](references/identity-and-my-work.md) before normal
   authentication. Never print or copy the separately delivered credential.
2. Read [identity-and-my-work.md](references/identity-and-my-work.md), and
   find your own agent key in the order given in
   [Find Your Agent Key](references/api-and-mcp.md#find-your-agent-key). With
   no key, stop and send the operator the message in
   [When No Key Is Present](references/api-and-mcp.md#when-no-key-is-present);
   never ask for a key in chat.
3. Read actor identity, scopes, server/API contract, work policy, concurrency
   limit, and feature keys from the live capability response when available.
4. Use assigned mode only when the server advertises every feature below.

<!-- BEGIN GENERATED: WORKCHORD-ROLE-FEATURES -->
Assigned mode (`assigned-work v1`) requires every one of these live features; this list is generated from the role package metadata:

- `actor-task-assignments`
- `agent-capabilities-v1`
- `agent-discovery-triage-v1`
- `agent-team-master-v1`
- `atomic-begin-submit`
- `atomic-renew-v1`
- `canonical-task-brief-v1`
- `complete-task-context`
- `fenced-claims`
- `my-work-v1`
- `review-provenance-v1`
- `snapshot-pagination-v1`
- `typed-rework-recovery`
- `work-etag-v1`
<!-- END GENERATED: WORKCHORD-ROLE-FEATURES -->

5. Otherwise use supervised mode (`supervised v0`) only with one task ID explicitly handed off by
   a PM or human. Never select a task from the global ready list in v0. The name
   belongs to the server mode only. A coordinator that keeps the WorkChord state
   for you works in either mode; see
   [Work Under A Supervising Coordinator](#work-under-a-supervising-coordinator).
6. Stop on an incompatible contract, disabled identity, missing execution
   scope, ambiguous actor, or any concurrency policy other than
   `max_parallel_work=1`.

Model-aware execution is additive to assigned mode. Use it only when the live
capability response advertises `model-aware-routing-v1`, reports effective
`enforced` mode, and the selected assignment, complete context, and
atomic-begin metadata expose one explicit model binding. In `off` or `shadow`,
do not attempt model-aware begin; obey the work decision and request PM/operator
reconciliation for any inactive queued model-aware assignment. Otherwise
follow the base assigned-work lifecycle without claiming that the runtime model
was selected or verified by WorkChord.

Keep credentials in the client secret store. Never put a key, claim identifier,
fence value, full prompt, or other secret in task prose, events, logs, or
artifacts.

A server may tell you that your key's principal holds no project role
(`access_notice` with the code `no_project_membership` in the capability
response or `GET /api/auth/me`). Empty lists and `404` are then expected. Do not
retry, and do not report the work as missing: give the PM or the owner the
`principal_id` from the notice and wait for a role. Never grant a project role
yourself, least of all to your own principal; project roles are the owner's, and
the PM grants those of other agents only while preparing the owner's switch to
managed sign-in.

After authentication, re-read capabilities and confirm the active actor ID and
`agent-team-master-v1` feature match the acknowledged handoff. Retain the
handoff topology and package identity for conflict reporting. The `/me/work`
decision remains authoritative; runtime readiness is not permission to
self-select work.

## Execute One Work Decision

1. Fetch the authoritative current/next work decision.
2. Obey its state exactly:

   - `resume`: resume only the returned current assignment and run.
   - `start_assigned`: begin only the returned next assignment.
   - `wait`: do not begin early; poll at or after the server-provided time.
     The blocker codes say what holds the task back; only the PM changes the
     plan. A calculated start date in the future is not a reason to wait when
     the decision is `start_assigned`: begin, and the server moves the dates.
   - `no_work`: report idle state and stop this cycle.
   - `attention_required`: perform no new work; report the recovery codes and
     request PM/operator action.

3. Do not infer priority from the global ready list, notifications, labels,
   profile matches, task IDs, or local state. Treat notifications as refetch
   hints only.
4. Keep exactly one current task at most. Multiple current items or a policy
   above `max_parallel_work=1` are incompatible with this skill version.

## Validate Before Mutation

Read [task-context-and-scope.md](references/task-context-and-scope.md), then
re-fetch the selected task's complete context and timeline. Confirm the exact
assignment, task and version, queue revision, dependency states, readiness,
structured brief, reviewer, expected evidence, and current claim/run summary.
For model-aware work, also confirm the assessment/policy version, selected
model-binding ID/revision, configured alias, required capability envelope, and
routing snapshot match across the assignment and context.

Stop and escalate before beginning when scope, acceptance criteria,
verification, dependencies, authority, or assignment identity is missing or
contradictory. Never repair PM-owned scope, priority, dates, dependencies,
assignee, milestone, agent assignment, queue rank, or reviewer yourself.

A task that was rejected twice or more needs an acceptance matrix that the PM and
the reviewer signed for the current brief. Without it, or when it does not match,
do not begin, and tell the PM, as in
[Check the handoff](references/task-context-and-scope.md#check-the-handoff).

A task that reaches you should be fully planned: its assignee is the capacity
row of your own profile, its dates are calculated, and its assignment names a
reviewer other than you. When one of these is missing, the work decision still
governs what you do. Report the gap to the PM once, as described in
[task-context-and-scope.md](references/task-context-and-scope.md#report-plan-gaps-without-repairing-them),
so the plan people read matches the work you do.

Before the first edit, list the cases that the change has to decide, as in
[Before You Build](references/task-context-and-scope.md#before-you-build).

## Begin Or Resume

Report the runtime alias you actually observed, including its effort suffix
when present. A catalog key identifies a record and can survive a model change.
Never substitute it for runtime evidence or infer a model from the task. For
supervised work send the observed alias in `model`, and for enforced work in
`resolved_model_id`. Recheck before submission and send `observed_model`.
If the runtime changes, stop, checkpoint retained output with the final
observation, and request PM recovery. If no observation is available, tell the
PM and leave it unknown. A matched self-report is not independent verification.

Read [claim-run-and-task-state.md](references/claim-run-and-task-state.md).

- Prefer the server's atomic begin action. Supply its assignment ID, queue
  revision, lease request, safe run metadata (including the harness session
  identifier when your runtime gives you one), and one deterministic
  idempotency key. Compare the context task version with the assignment-bound version
  before calling; the server revalidates that binding inside begin.
- For model-aware work in effective `enforced` mode, also send the exact
  assigned binding ID/revision and the runtime's observed resolved model
  through the advertised begin fields. Never substitute another binding, omit
  required model evidence, or switch models unilaterally. A planned model
  choice guides dispatch. Start from the exact assignment and report a
  conflict between the saved choice and the assignment to the PM. If a
  model-bound assignment is stale, mismatched, or unsupported by the live
  mode, follow `attention_required`. In `off` and `shadow`, an unbound
  assignment follows supervised compatibility rules.
- When the runtime supplies its session identifier only after begin, or you
  resume under a new session identifier, declare it on your running run
  (`agent_declare_run_harness_session` or
  `POST /api/agent/me/runs/{run_id}/harness-sessions`) when `GET /api/auth/me`
  lists `run-harness-sessions-v1`. See
  [claim-run-and-task-state.md](references/claim-run-and-task-state.md#record-the-harness-session).
- When begin is refused with `supplier_quota_exhausted`,
  `supplier_cost_limit_reached`, `agent_cost_allocation_reached` or
  `agent_cost_allocation_missing`, stop and do not retry. Report the refusal
  detail to the PM; a weekly hold ends at the `resets_at` in the refusal.
- A prerequisite that is accepted and awaiting its merge on an agent reviewer's
  approval lets your work start; on a person's or an operator's approval it
  starts after the merge. Branch from the prerequisite's approved head. When the board shows
  "Prerequisite acceptance changed", rebase on the prerequisite's current
  candidate before you submit.
- Name the branch `wc-<task-id>-<short-slug>` and record it at begin, as in
  [Record Where The Code Went](references/claim-run-and-task-state.md#record-where-the-code-went).
- Before you change a file, a database or a page, confirm your working copy, your
  environment and the connections your commands really use, as in
  [Check before you write](references/claim-run-and-task-state.md#check-before-you-write).
  Use an exclusive service or browser only while the PM names you as its one user.
- Replace cached assignment, task version, claim/fence, expiry, and run values
  with every authoritative response.
- For normal work, accept only the server-owned `planned -> active` transition.
- For explicit rework or recovery, accept an already-`active` task and begin a
  new fenced run; do not perform a cosmetic status transition.
- In supervised v0, follow the documented claim/start/activate sequence and
  stop for PM reconciliation after any partial or ambiguous result.

## Work Inside The Lease

- Execute only the accepted scope.
- Renew with jitter around one-third to one-half of the lease lifetime. Stop all
  task-bound writes immediately after lease or fence loss.
- Emit bounded progress/checkpoint events and durable artifact links. Keep raw
  logs and sensitive data elsewhere.
- When someone else uses what you write to, pause that operation and tell the PM,
  as in [Pause on a collision](references/claim-run-and-task-state.md#pause-on-a-collision).
- End only what you started, by its own ID, never by name or pattern, leave shared
  services alone, and give every experiment, fuzz run and timing script a hard
  time limit, as in
  [End only what you started](references/claim-run-and-task-state.md#end-only-what-you-started).
- Give the coordinator the existing job handle for long-running work while you
  work on the task. Use the
  [first submission checklist](references/claim-run-and-task-state.md#submit)
  when handing the candidate to review.
- Use the claim-bound discovery action to create linked Triage for genuine
  out-of-scope work. Do not absorb it into the current assignment.
- Report a blocker as a claim-fenced `agent.blocker` task event whose
  `blocker` field states the reason. It marks the task Blocked for people, with
  your name in the task's Activity, and leaves the task version unchanged. Only
  the PM or a person removes the block. A blocker on a run event stays attempt
  evidence and does not mark the task. Do not silently choose replacement work.
- When your own runtime refuses an action (a permission prompt that is denied,
  a sandbox or safety check), do not retry it another way, such as through
  another command, tool, script or transport, and do not ask another agent or
  session to do it for you. Stop that step and report a blocker that names the
  exact action you tried and quotes the refusal text. Under a supervising
  coordinator, put the same two facts in your report to it. Continue only with
  work that does not depend on the refused action. See
  [When your runtime refuses an action](references/events-errors-and-recovery.md#when-your-runtime-refuses-an-action).
- Distinguish reasoning/context/tool insufficiency from access, dependency,
  credential, scheduling, and external-service blockers. Report observed facts;
  do not request or perform a model-tier change yourself.

Use [events-errors-and-recovery.md](references/events-errors-and-recovery.md)
for event contents, retry rules, failures, cancellations, and inconsistent
state.

## Report Harness Usage And Quota

Use the quota mode resolved for the assigned binding. For a subscription,
report the harness's weekly windows at begin and after submit. For a paid API
binding, report observed run usage with canonical token names and supported
cost evidence. With explicit `free_local` coverage, WorkChord records the run
and elapsed time at zero supplier charge. Report usage when you observe it.
If coverage is missing or the server refuses a start, give the PM the exact
actor, binding and reason code and wait for a fresh assignment decision.
Follow
[Report Harness Quota](references/events-errors-and-recovery.md#report-harness-quota).

## Check Interface Changes And Admin Screens

Run the frontend suite with the project's documented test command and rerun a
failing file alone before you report a failure. Report both runs; a pass alone
does not clear the first failure. Check an admin-only screen in a
disposable seeded workspace when the project provides one, or through a
read-only agent admin session, never with a real server's admin key. Never request, receive, or send the admin key;
read admin facts only with your own key and the `admin:read` scope, through the
reads and tools in
[api-and-mcp.md](references/api-and-mcp.md#read-admin-facts-without-the-admin-key).
When your runtime cannot save a screenshot, report a rendered check in writing:
the steps taken, the page text or accessibility tree, the computed values the
criterion depends on, and the result observed per width and language. Follow
[Check Interface Changes](references/task-context-and-scope.md#check-interface-changes).

When a change adds or changes an MCP tool that writes or removes data, every
such tool must require a mutating scope; a tool with no scope, or only a read
scope, lets a read-only key change data. Run the project's runtime boundary
test before you submit, and report its result in the evidence.

## Submit Or Stop

1. Re-fetch the work decision and complete context.
2. Confirm that the assignment, task version, live claim/fence, and running run
   still match. Confirm that you searched beyond the edited files for what the
   change reaches, ran the new and changed tests from a clean export of the
   commit, and saw each one that a criterion relies on fail without the behavior,
   or say why a check does not apply. Give the revision and the result of every
   check, the passed, failed and skipped counts of every test run, and every gap,
   as in
   [Check What The Change Reaches](references/task-context-and-scope.md#check-what-the-change-reaches)
   and the sections after it. Stop your unfinished background jobs, and state that
   none is left and which resources you keep, as in
   [Leave nothing behind](references/claim-run-and-task-state.md#leave-nothing-behind).
3. Prefer atomic submit to record final evidence, finish the run, transition
   `active -> resolved`, fulfill the assignment, and release the claim. Send
   the branch, every commit, and the pull request, or the base commit of a range
   without one, and put the task's `WC-<task-id>` key in commit and pull-request
   text, as in
   [Record Where The Code Went](references/claim-run-and-task-state.md#record-where-the-code-went).
   A task that changes no repository states why in `delivery_trace.none`.
   When every acceptance criterion already holds at the base commit, the
   outcome is **already true, verified**: check each criterion at the base,
   submit one completed criterion entry per criterion with the base SHA, the
   check and the observed result as its evidence, claim no commit, pull
   request or other delivery link, give the reason in `delivery_trace.none`,
   and never report it as an implementation. Follow
   [Already True, Verified](references/claim-run-and-task-state.md#already-true-verified).
4. On failure or cancellation, use the typed terminal action so the run,
   release, and PM recovery signal remain consistent.
5. In supervised v0, use the documented multi-call sequence and surface every
   partial result for reconciliation.
6. Never transition `resolved -> closed`, verify your own high-risk work,
   self-assign, reassign, reorder, or silently continue onto another task. A
   task closes only through a review (the assigned reviewer's verdict, or a
   person's `POST /api/tasks/{task_id}/review`); a status change to closed is
   refused.
7. Preserve the selected binding and reported-model evidence in the run and
   handoff. Never describe a matching self-report as independent attestation.

## Work Under A Supervising Coordinator

A PM or coordinator may hand you one task and keep the WorkChord state, the
pull request, and the merge. In any server mode:

- Change no WorkChord state the coordinator kept; it records start, submit,
  review, and close. The task brief still binds you: confirm its code pointers
  against the code.
- Create your branch from the base the coordinator names, with the name it
  gives. Push only that branch, with an explicit upstream on the first push.
  Never push the base, force-push a branch you did not create, or open, merge,
  or close a pull request.
- For a stacked task, branch from the predecessor's head the coordinator names
  and say what you are stacked on.
- Ask the coordinator for your entry in a shared ordered sequence, such as a
  database migration number, and name the number you used in your report.
- Write the pull-request description where the coordinator asks: a summary,
  each acceptance criterion with how it is met and its evidence, the checks you
  ran with exact commands and results, a skill or documentation follow-up (or
  "none") for guidance you were not allowed to change, and known gaps.
- Keep task numbers, iteration or release names, and other planning provenance
  out of code, comments, identifiers, test names, and fixtures.
- Clean up what you started, as in
  [Leave nothing behind](references/claim-run-and-task-state.md#leave-nothing-behind).
- End with a short report: branch, head commit, where the description is, test
  results, gaps, the statement that no background job of yours is left, the
  resources you keep, and each defect or friction you noticed in WorkChord itself
  (server, interface, role skills, workflow) with what you observed, as
  candidate Triage items.
- Start that report with your model and harness, the head commit and the
  commit range of your work (base and head), so the coordinator can record
  them on the task.

An integration task combines already-reviewed member branches into one batch
branch. Follow [integration-tasks.md](references/integration-tasks.md) for the
merge order, the conflict policy by kind of file, verification, and the batch
description. When the coordinator asks you to bring a branch up to date with its
base, follow [When CI fails or the base
moves](references/integration-tasks.md#when-ci-fails-or-the-base-moves) there.

A serial subtask is committed on its parent's batch branch after the subtask
before it. Start from the exact head commit the coordinator names, end every
commit with the trailer `WorkChord-Task: WC-<task-id>` of your subtask, and
report the base (the commit you started from) and the head of your range, as in
[Work on a serial lane](references/integration-tasks.md#work-on-a-serial-lane).

## Use The Shared Names

Write events, blocker reports, discovery Triage items, and submitted evidence
with the names in [workflow-and-names.md](references/workflow-and-names.md), so
people see the same words in WorkChord. "Submit for review" makes the task
Implemented; only an independent reviewer makes it Accepted.

## Choose The Transport

Read [api-and-mcp.md](references/api-and-mcp.md) before making calls. Prefer MCP
when the client already exposes the WorkChord tools; otherwise use REST.
Do not mix transports during one mutation unless recovery requires an
authoritative read and preserves the same actor identity.

Apply this control rule throughout:

```text
read authoritative state
  -> perform one bounded mutation
  -> accept returned versions and fences
  -> re-read affected state
  -> record evidence or escalation
```

<!-- BEGIN GENERATED: WORKCHORD-RUNNER-LIFECYCLE -->
Before any runner operation, read the live capability response and follow [runner-lifecycle.md](references/runner-lifecycle.md). It fixes ownership, fallback, handoff, rework and evidence for one candidate, and the PM, worker and reviewer roles carry the same text.
<!-- END GENERATED: WORKCHORD-RUNNER-LIFECYCLE -->
