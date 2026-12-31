# Assignment, Scheduling, and Delivery Control

Use this reference to route definition-ready work, create an ordered dispatch, schedule it against capacity, and supervise execution without taking over worker-owned state.

## Contents

- [Route capacity ownership](#route-capacity-ownership)
- [Route exact actor and model bindings](#route-exact-actor-and-model-bindings)
- [Check quota, cost, and model choice before assigning](#check-quota-cost-and-model-choice-before-assigning)
- [Dispatch exact actors](#dispatch-exact-actors)
- [Give each lane its own resources](#give-each-lane-its-own-resources)
- [Order assigned work](#order-assigned-work)
- [Schedule and re-read](#schedule-and-re-read)
- [Forecast elapsed time](#forecast-elapsed-time)
- [Add urgent work during an active iteration](#add-urgent-work-during-an-active-iteration)
- [When a transition is refused](#when-a-transition-is-refused)
- [Supervise delivery](#supervise-delivery)
- [Restart session-limited agents](#restart-session-limited-agents)
- [Stop work by postponing it](#stop-work-by-postponing-it)
- [Coordinate a maintenance window](#coordinate-a-maintenance-window)
- [Complete phase contracts](#complete-phase-contracts)

## Route Capacity Ownership

1. Read task assignee recommendations after completing the task brief and capability labels.
2. Compare each candidate's score, confidence, matched skills, weakness matches, workload warnings, and rationale.
3. Read the candidate's current profile, iteration capacity, workload, and vacations. Do not rely only on the recommendation summary.
4. Consider review independence, production access limits, domain context, and planned operational load.
5. Choose one iteration `TeamMember` as capacity owner and write its ID to `Task.assignee_id`. For agent work, choose the row of the profile that the agent you intend to dispatch is bound to; the later assignment must match it.
6. Re-read the task, member workload, and readiness after assignment.

Treat recommendations as explainable advice. Do not auto-assign solely by top score, and never infer permissions from a capability profile.

For a bulk plan, give every planned leaf a capacity owner before the first schedule preview. Group the leaves by capability label, compare the candidate rows once per group, then write `assignee_id` task by task with each task's current version. Spread the effort against each row's free capacity instead of loading one row. The scheduler skips a leaf without an owner and reports it as `no_assignee`.

The top team-member/capacity recommendation is never an exact actor or model
selection. It may inform `Task.assignee_id`, but exact dispatch requires the
separate roster, assessment, routing-preview, and assignment contracts below.

## Check Reviewer Feasibility

For planned work and released recovery, check independent review before
selecting a delivery candidate. Check again immediately before the execution
assignment or recovery requeue. Require `reviewer-feasibility-v1` from
`GET /api/agent/capabilities` and PM `planning:read` on the bound project. Without the
feature or a permitted read, hold new starts and tell the operator.

1. Read the current task, project-visible roster and current routing assessment.
   If no current assessment exists, return to planning. Author an assessment
   separately under the applicable write policy. Never lower its requirements
   to fit the roster.
2. Use `GET /api/agent/tasks/{task_id}/reviewer-feasibility` or MCP
   `agent_get_reviewer_feasibility` with `expected_task_version`,
   `executor_actor_id`, `executor_binding_id`, `reviewer_profile_id`,
   `reviewer_binding_id` and the current `assessment_id`. When the ID is
   omitted the server looks for the current assessment. The read creates
   no assessment, preview token, assignment, reservation or claim.
3. Accept only `eligible` with the exact identities and no blockers. The one
   exception lets you queue an assignment anyway: without enforced routing, when
   `current_work_conflict` is the only blocker because work already running or
   queued has only to finish (step 6 of
   [Add urgent work during an active iteration](#add-urgent-work-during-an-active-iteration)).
   Keep the task version, assessment, policy and returned `revisions`. Report
   `blocked` or `insufficient` with the required and observed levels,
   `blocker_codes`, `responsible_role` and `next_step`. A stale acknowledgement
   needs the runtime owner. A missing skill needs the operator to verify the
   qualification or the PM to select another qualified candidate. Never grant
   skills, roles or project access from this flow.
4. Re-read the same proposal after checking the plan, quotas and assignment
   context. Any change to the identities, assessment, policy or revisions
   requires fresh selection. Keep the existing execution routing preview,
   approval and claim checks. The feasibility result grants no dispatch right.
5. On submission re-read the exact delivery, contributors and publisher policy.
   Require a fresh formal verification preview and an independent assignment.
   A later contributor or changed publisher can disqualify an earlier candidate.

## Route Exact Actor and Model Bindings

Use this loop only when the live capability response advertises
`model-aware-routing-v1`, reports effective `shadow` or `enforced` mode, and
the live operation metadata contains the matching assessment and preview
fields. In `shadow`, perform steps 1 through 6 only, retain the preview as
comparison evidence, and use supervised compatibility dispatch without a
model-aware selection claim. Perform model-bound assignment steps 7 and 8 only
in effective `enforced` mode with matching assignment and begin-evidence
fields.

1. Re-read the definition-ready leaf, current task version, capacity owner,
   current typed assessment, bounded immutable assessment history, policy
   version, dependencies, schedule, workload, vacations, exact actor roster,
   and active model bindings.
2. Reject a missing or stale assessment. Require exactly one current immutable
   assessment for this task/policy version; do not reuse an assessment from an
   earlier task version or average away an advanced axis.
3. Request a non-dispatching routing preview for purpose `execution`. It does
   not mutate task or assignment state; `shadow` may append bounded audit
   evidence. Preserve its preview ID, input digest, generation/expiry time,
   assessment ID/version, task version, actor queue revisions, binding
   revisions, ordered eligible candidates, excluded candidates, blocker codes,
   and review policy. If a named team member or binding is in neither list
   because rows were omitted, repeat the same preview with `focus_actor_id`
   and optional `focus_model_binding_id` to see its exact row and blockers.
4. Inspect every hard exclusion. Require actor authorization and purpose
   compatibility, matching profile/capacity ownership, skills and weaknesses,
   adequate model/tool/data-policy metadata, availability, workload, vacation,
   queue, schedule, and one-current-task compliance. A profile, model, or cost
   match cannot bypass any hard gate.
5. Rank only eligible candidates. Within the best adequacy and availability
   class, prefer a local-first entry, then the lowest-cost adequate binding; then apply the advertised
   queue, schedule, latency, and stable actor-ID tie-breakers. Cost or latency
   never compensates for missing permission, skill, tier, tool, policy,
   independence, or capacity.
6. If no candidate is eligible, create no assignment. Preserve the returned
   blockers and choose a legitimate PM action: clarify, decompose, reschedule,
   defer, change supported planning inputs, or ask an operator to correct
   staffing/binding metadata. While work is issued, time each such change as
   [Changes that make issued work stale](#changes-that-make-issued-work-stale) says. Never lower a hard minimum
   silently or mutate a model binding as a normal PM.
7. Create the assignment with the current task/assessment/policy versions,
   selected actor and model-binding ID/revision, routing preview ID and complete
   digest, purpose, queue data, deterministic idempotency key, rationale, and
   correlation ID. Let the server recompute eligibility and generate the
   bounded routing snapshot; do not submit client-authored candidate evidence
   as authoritative truth.
8. Re-read the task, assignment, actor queue, selected binding, and server-owned
   routing snapshot. Confirm that the selected versions and reason codes match
   the decision and that the snapshot contains no credentials, prompts, or raw
   logs.

Discard the preview and start again after expiry or any task, assessment,
dependency, capacity, vacation, actor policy/queue, binding, reviewer, purpose,
or topology-membership change. On stale-candidate or digest conflict, refetch
authoritative inputs, read the assessment history, create a new assessment only
when a new task version requires one, and generate a fresh preview.
Reassignment or any update that changes actor, binding, purpose, or reviewer
also requires a new preview; queue-only reordering may reuse evidence only when
the live policy explicitly permits it.

Low confidence is not a hard-blocker override. Clarify or seek supervised
judgment when confidence is below the live policy threshold. If the effective
mode is `off` or `shadow`, or the model-aware feature or one required live
operation is absent, keep the assigned-work queue only when its base feature
set is complete, use the existing supervised capability/capacity comparison,
and label the actor/model choice as not model-aware. A shadow preview is
comparison evidence, not assignment authority.

## Check Quota, Cost, and Model Choice Before Assigning

When the server lists `agent-quota-coverage-v1`, check the approved quota source
for the exact actor and binding before activation, planning or dispatch. This
applies to PMs, workers and verifiers. A mixed local and remote actor can use
different sources by binding. Ask the operator to repair missing coverage.

1. **Capacity.** Read `GET /api/supplier-capacity?actor_id=<id>` (or
   `catalog_key=`), MCP `agent_get_model_capacity`. `available_hours` is how much
   planned work the agent's model can still take; compare it with the task's
   remaining effort. `status: learning` means the model has no weight yet (plan
   by days); `unknown` means no account or no measurement, not zero. Catalog and
   binding reads carry the same `capacity`.
2. **Quota sources.** For subscriptions, read `GET /api/supplier-accounts` (MCP `agent_get_supplier_quota`)
   for remaining quota, reset times, `stale` measurements and each actor's
   `session_limited_until`. `GET /api/supplier-accounts/resolve?catalog_key=` says
   which account a model draws on. For an API agent, read
   `GET /api/supplier-accounts/{account_id}` (`cost_limits`, `dispatch_holds`,
   `limit_notices`) and check the agent's allocation; poll `limit_notices` for
   new notices. `GET /api/supplier-accounts/{account_id}/runs?flag=unmeasured`
   (or `unreported`, `unconvertible`, `partial`) lists runs needing attention, and
   `flagged_runs` on the account counts them; ask the agent for the missing
   measurement or usage report. For `free_local`, confirm explicit local approval.
   WorkChord tracks run count and elapsed time with zero supplier charge. Plan
   within the calendar and queue, and use observed usage when available.
   An unlinked account, unknown price or a `local_first` flag alone leaves
   coverage unresolved.
3. **Iteration quota.** Before scheduling, read
   `GET /api/iterations/{iteration_id}/model-targets` and the schedule preview's
   `quota_utilization[]`, and set a model's share with
   `PUT /api/iterations/{iteration_id}/model-targets/{catalog_key}`
   (`planning:write`). `supplier_quota_overcommitted` and
   `supplier_quota_shared_overcommit` are refusals to fix: give the model less
   work, raise its target, or move work to another model or iteration.
   `supplier_quota_drift` lists tasks at risk in the current window; nothing
   re-plans by itself, so decide what to move. `supplier_quota_unknown` means the
   agent must report a measurement. Each quota finding carries `message` (in the
   workspace language), `message_key` and `params`. Its `percent_base` names what
   100% of `planned_units` and `available_units` stands for: `weekly_window`
   means one weekly window of a subscription (250% is two and a half weekly
   windows), and null means the amounts are money. `planned_percent` is the
   planned amount as a percentage of `available_units`. Quote quantities with
   their base. For quota rows, ignore the availability percentage and the
   shared-profile day overlap.
4. **Model choice.** On Team → Models, use Needs model for planned agent work
   that lacks a first execution model. Over MCP, read `agent_get_task_model_options`.
   Inspect the task version, effective team, exact actor and binding, capacity
   row, quota mode, and any refusal reason. A missing brief or iteration is a
   prerequisite. Leave a human assignee, an existing model, or live work in
   place. Reconcile text routing explicitly. If no assignee is recorded, ask a
   person to select the actor and row before saving.

   Look the model up with `GET /api/agent/model-cards`
   (`domain`, price caps, `catalog_key`; MCP `agent_list_model_cards`, then
   `agent_get_model_card`) and read the verdict, domain strengths and price
   cliffs. Cards are reference only and never change routing. Writing a card needs
   `catalog:write` (`agent_create_model_card`). A benchmark may omit `as_of` when
   its source gives no date; read it as undated, and weigh it below dated scores.
   A price may carry `effective_until` (its last day, for example a promotion);
   check it before you rely on the price for a cost estimate. A run that starts
   after that day is not charged at the card's price: its charge is
   provisional, with the reason `card_price_expired`. A domain strength
   may carry a readable `title`; filter by the `domain` key.

   Save the reviewed pair with `agent_set_task_model` and the task's
   `expected_version`, the option's `actor_id`, `binding_id`, `revision`
   and `assignee_id`. For example, when two workers share one profile and the
   owner approves the worker's non-default binding, use that worker's exact
   actor and binding IDs with the shared row ID. The save records the first
   rung, preserves the reviewer and escalation ladder, and returns a new task
   version without enqueueing work. Re-read and review if the version or
   option revision changes.

   Dispatch separately. Recheck team membership, project access, runtime
   readiness, quota, and reviewer independence. In enforced mode, make a
   fresh routing preview for the saved actor and binding. A refusal or
   changed choice returns to the PM for a decision. A shadow preview is
   advisory. In off mode use the supported supervised assignment path.
5. **Refusals and holds.** The dispatcher holds work with
   `supplier_quota_exhausted` when the model has no quota left, and begin refuses
   with `supplier_cost_limit_reached`, `agent_cost_allocation_reached` or
   `agent_cost_allocation_missing` when a cost limit applies. Never retry the same
   assignment in a loop: assign another agent or model with capacity, wait for
   the hold's `resets_at`, or ask the owner to raise the total or the allocation
   (only a person can). Tell the owner when no agent has capacity.

An operator can set a model's weight by hand with
`PUT /api/supplier-accounts/{account_id}/models/{catalog_key}` (`person_weight`,
`null` clears it); `suggested_weight_per_hour` shows the learned value beside it.

## Dispatch Exact Actors

### Assigned-work v1

Use exact actor dispatch only when the server advertises a durable assignment contract and an enabled actor roster. Confirm that the actor is already provisioned, enabled, compatible, appropriately scoped, and bound to the intended profile. For model-aware routing, require effective `enforced` mode and complete the preview loop above before mutation; for `off`, `shadow`, or compatibility routing, state that no enforced model-aware adequacy claim was made.

Create or update an audited assignment with:

- task ID and current task version;
- exact actor ID;
- purpose `execution` or `verification`;
- queue class `normal`, `rework`, or `recovery`;
- lifecycle state, explicit queue rank, and optional not-before time;
- capacity owner/profile and reviewer;
- routing rationale and matched capabilities;
- for model-aware dispatch, assessment/policy versions, selected model-binding
  ID/revision, preview ID/digest, and server-generated routing snapshot;
- rework, recovery, reassignment, or cancellation reason when applicable.

Use the server's assign, reassign, reorder, cancel, rework, and recovery commands exactly as advertised. Stable v1 assignment and recovery writes require an expected assignment/task token, one deterministic idempotency key, a concise rationale, and a correlation ID; REST carries the last three as `Idempotency-Key`, `X-Agent-Rationale`, and `X-Correlation-ID`, while MCP exposes named arguments. Re-read the assignment and actor queue after every command.

Never let assignment bypass definition or start readiness. Never treat assignment as claim ownership.

Keep dispatch bound to the plan:

- Pass the task's assignee as `team_member_id`. The server refuses a row from another iteration, and refuses a row that differs from the task's assignee. When you omit the field, the server uses the task's assignee.
- Dispatch to an agent bound to the assignee row's profile. Enforced model-aware routing refuses any other agent with `actor_capacity_profile_mismatch`, and a task without an assignee with `capacity_owner_missing`. In supervised compatibility routing the server does not check this for you; hold to it anyway, or Gantt names one assignee while another agent does the work.
- To send the task to a different agent, first move the task to that agent's row, preview and apply the schedule, and then create the assignment.
- An agent that works on a task without an assignee counts against the plan as `agent_working_no_capacity`. Never dispatch such a task to get work moving; assign and schedule it first.
- Pass `reviewer_profile_id` on every execution assignment. Choose a profile other than the assignee row's profile.

### Supervised v0

An older or partially upgraded server may expose only an iteration capacity
assignee and global ready list, without durable actor-specific assignment or
actor roster/profile binding. Apply all constraints:

1. Select one ready leaf task under direct PM or human supervision.
2. Choose one already provisioned unique worker outside the task record.
3. Hand the exact task ID and expected outcome to that worker through the trusted orchestration channel.
4. Record the exact task-to-actor handoff in the trusted human/orchestration record available to the supervised deployment. Do not pretend that this record is a durable v1 assignment or include claim or credential data.
5. Do not claim the task on behalf of the worker.
6. Do not call the global ready-list ordering a worker queue.
7. Do not dispatch a second current task to the same actor.

Keep unattended parallel dispatch disabled in supervised v0. Assigned-work v1
adds durable controls but still permits only one current task per actor; higher
concurrency requires a later API and skill version.

## Give Each Lane Its Own Resources

A lane here is one worker or reviewer at work while others are; in a serial lane,
the subtasks take turns in one. A separate folder separates only files: lanes on
one machine still share services, addresses, saved sign-ins, browsers and
computing time, also when they run in different clients. Decide who uses what
before the lanes start. In a coordinator run, the coordinator does this.

### Allocate before dispatch

| Resource | Give each lane |
| --- | --- |
| Working copy | One of its own, with the repository, the branch and the start commit. A reviewer gets the commits to review and makes a copy of its own, never the worker's working copy. |
| Environment | Its own dependencies, settings, caches and temporary folders, wherever the work writes to them. |
| Connections | The server, database and account it may write to, preferably an instance of its own, and what it may only read. Never a credential. |
| Exclusive: a service with one set of data, a device, a browser whose window, profile or sign-in is shared, a machine that must be quiet for a measurement | One named user at a time, and who comes next. |
| Shared: something that others rely on too, whoever started it, such as a database server, the service that runs the containers, or WorkChord itself | The name of its owner. Lanes use it and never stop, restart or reconfigure it. |

1. **Read the needs from the briefs.** When two lanes cannot be separated and
   cannot take turns, run one after the other.
2. **Tell each lane before its first write.** Put its allocation in the `reason` of
   its assignment, or in the message that starts it in a coordinator run. Others can
   read a `reason`: put no credential and no private address in it, and say in words
   which server or folder you mean. Keep the whole list, with every change, in your
   run record. For rework, a worker's own resources stay its own, but name the user
   of an exclusive resource again.
3. **Identify a resource by verified ownership and scope:** its machine, what it
   reports about itself, who was given it, and for which task. A folder name, a
   client's own directory or a session identifier proves none of this.
4. **Do not assume a shared folder.** On a machine you cannot see, name what has
   to be separate, and let the agent there choose it, check it and report it.
   Lanes on different machines exchange commits by full ID through a repository
   that both reach, and results as quoted receipts without credentials, personal
   data and private addresses. Have the commits shared before you hand them to a
   reviewer or to the next worker on another machine.

Every lane checks its allocation before it writes. When it reports a difference,
correct the allocation; do not tell it to go on.

### Settle a collision or an interrupted handoff

- **Collision.** The lane that sees it pauses the affected operation and tells you.
  Name one user of the resource and tell every lane concerned. The others wait, or
  get an instance of their own. Do not leave it to the lanes, and have each check
  that ran during the collision repeated.
- **Handoff.** Give an exclusive resource or a working copy to the next lane only
  after the present user said that it is free and in which state, and you checked
  for leftovers.
- **Interrupted handoff.** Silence is not a release. An ended run or an expired
  lease changes a record; it does not show that the processes ended. Start the
  present user again to give the resource back. When it cannot return, check for
  leftovers without it, ask the owner of the resource whether it may be reset, and
  only then name the next user.

### Check for leftovers

Do this after every hand-in, a worker's or a reviewer's, and after an attempt that
stopped or was interrupted, before you use the result or give the resources on.

1. **Read the statement.** The agent states that no background job of its own is
   left and which resources it keeps. Ask for it when it is missing.
2. **Look for yourself.** Compare the running jobs, containers and services, the
   working copies and the scratch files on the machine with your list. When you
   cannot reach the machine, ask an agent or a person there to look. The statement
   alone is not the check.
3. **Send a leftover job back to the agent that started it.** That agent ends it by
   its own ID, corrects its statement and says whether any evidence relied on it.
   Hold the lanes that the job disturbs.
4. **When that agent cannot return,** or nobody knows who started something that
   runs, give the ID, the command, the start time and the machine to the person
   responsible for that machine, who decides and ends it.
5. **Record each resource that is kept:** what it is, its machine and ID, who
   started it, why and until when. Ask that agent to end it when it is no longer
   needed. Remove files, working copies and branches only when their agent named
   them to you, one by one.

### Follow the same rules yourself

These rules bind you and a coordinator as they bind the lanes:

- End only what you started, by its own process or task ID, after you confirmed
  that the ID still belongs to it. A session you started is yours to end; a job
  that this session started is not. Never end anything by name, by a pattern or by a
  list that a search produced: such a match also hits other agents' programs and
  shared services, and a tool can read an option as one more pattern.
- Never stop, restart or reconfigure a shared service without its owner's word,
  given for this service and this occasion. When you pass it on, say who gave it.
  Your own wish is not the owner's word.
- Give every experiment, fuzz run and timing script its own hard time limit that
  ends it also when you are gone, and stop your unfinished background jobs before
  you hand your work to someone else.

### Worked example: two lanes, one service, a remote reviewer

Workers A and B run on one machine, in two different clients. Reviewer R runs on
another machine. One test service S with one set of data is exclusive, and A is
named as its user, then B.

| What happens | What each one does |
| --- | --- |
| **Collision.** B's settings inherit a saved address, and B's check before writing shows that its test would write to S, which holds A's data. | B pauses that test, goes on with work that does not touch S, and tells the PM. It does not clean or restart S. The PM confirms A as the user and lets B start an instance of its own. B sets its address explicitly and checks again. B wrote nothing to S, so A's results stand; otherwise A would repeat the checks that ran meanwhile. |
| **Interrupted handoff.** A's client stops at a session limit before A says that S is free. B's turn is next. | The PM does not give S to B, although A's lease has expired. It starts A again. A finds its test job in its own record by ID, command and start time, ends it by that ID, and says that S is free and which data it holds. The PM checks for leftovers and then names B. If A cannot return, the person responsible for the machine ends the job, and the owner of S decides about its data. |
| **Leftover job.** A submits and states that no job is left. The PM finds a timing script that still runs. | The PM ends nothing. A ends the script by its own ID and corrects its statement; no commit changes. A result of that script that the evidence already names has to come from a run that finished. The script should have had its own time limit. |
| **Remote review.** R cannot open A's folder or reach S. | The PM has A's commits shared and gives R the full base and head IDs and A's quoted receipts, without credentials and private addresses. R makes its own copy at the head and runs the checks on its own instance. One result exists only in a log on A's machine: R holds its verdict until A has quoted the deciding lines. |
| **Kept resource.** The PM asks A to keep a migrated test database for a follow-up. | A reports the database, its machine and ID, that A started it, why it stays and until when, and states that no job is left. The PM records it and later asks A to end it. |

## Order Assigned Work

In assigned-work v1, set queue order explicitly. Expect the server to select work by:

1. a compatible resumable current execution;
2. assigned rework;
3. assigned recovery;
4. normal assigned work whose not-before or scheduled start is due;
5. future assigned work as `wait`, never as early-start permission.

Within one queue class, order by explicit queue rank, priority (`1` highest), not-before or scheduled start, task `sort_order`, and task ID as a stable tie-breaker. Require the work response to include its selection reason and complete sort tuple.

Give each agent's queue the order its assignee row has on Gantt. An agent starts the first item of its queue whose dependencies are done, so the queue order and the dependency links are what keep the order of the work. Dates do not: see [Start order and dates](#start-order-and-dates).

Treat pagination cursors as opaque, actor-bound snapshots. Read the first work
page for the authoritative decision, then follow `pagination.next_cursor` only
to inspect the remaining ready and blocked collections. Restart at the first
page on `409 stale_cursor`; never act on a later page as if it changed `next`.
Verifier and recovery reads return `{items, pagination}` and follow the same
rule. REST `/me/work` may return `304` for a matching private weak ETag; retain
the prior body only when the request limit and cursor are identical, and use
the response's fresh `Retry-After` instead of the retained poll timestamp.

Keep verification-purpose assignments out of the implementation-worker queue.
Stable v1 supports only explicit `assigned_only` dispatch with one current
item. Treat managed unassigned-pool acquisition and higher concurrency as
future contracts, even if a newer server later exposes them.

Account for expected review effort in the task estimate and verifier workload
before dispatch. A planned verifier in an assessment or execution preview is
policy evidence, not a capacity reservation. After execution resolves and its
claim/run are terminal, request a fresh `verification` routing preview against
current independent actors and bindings before creating the verification
assignment. If review effort is material enough to require its own dates or
artifacts, plan a linked verification leaf task with its own capacity owner;
otherwise record the review allowance in the selected verifier's operational
load and do not claim that Gantt reserved it automatically.

In supervised v0, order work manually and hand off only the current explicit task. Treat task `sort_order` as tree order, not a reliable cross-project or per-worker queue.

## Schedule and Re-read

Dates are calculated. To move a task, change who does it, its effort, what it
waits for, or its earliest start. People see the same sentence on Gantt,
and its "Try changes" popover edits exactly those inputs. Never set a
task's dates directly to force a schedule; the next calculation overrules them.

A date is calculated only for a task that has an assignee in the iteration. Dates
on an unassigned task are leftovers or imports: people see them on Gantt as
dashed "no assignee" bars, and the next calculation clears them. Read
`plan-readiness` first and require the `team` and `blockers` checkpoints to be
`done` before you preview. For weekly drift, an operator can preview the
schedule while the warning remains. A scoped decision on Plan allows only
the exact supervised task named in the current quota review. It does not
authorize changing the schedule.

1. Read the iteration, calendar, tasks, dependency graph, constraints, capacity, workload, vacations, and current Gantt before scheduling.
2. Capture the affected task versions, dates, owners, effort, and current overload warnings.
3. Call `agent_preview_schedule` or the REST `/api/agent/planning/iterations/{id}/schedule/preview` command with required idempotency, rationale, and correlation metadata. It persists an exact receipt but rolls back hypothetical task dates.
4. Submit both the complete `expected_task_versions` map and the
   `expected_input_digest` from that preview to `agent_apply_schedule` or the
   matching REST apply route. The digest binds iteration/calendar dates,
   capacity, vacations, task scheduling fields, dependency edges, and active
   scheduling rules. Re-preview after any of those inputs change.
5. Inspect every scheduling decision, delayed or overdue result, workload issue, and task outside constraints.
6. Re-read Gantt, task dates and versions, member workload, readiness, project target risk, and dependent dates.
7. Adjust scope, effort, capacity, owner, constraints, dependency, deferral, iteration dates, or queue order explicitly, checking each against the [safe list](#changes-that-make-issued-work-stale) while work is issued. Re-run only after changing an input or recording why the same inputs need another attempt.

Do not hide schedule failure by deleting dependencies, removing vacations, lowering effort, or changing constraints without evidence. Scheduling can cascade dates; inspect affected tasks before dispatch.

Read the preview's `unscheduled` list before you apply. Each entry names a task and one reason code:

| Reason code | Correct this input |
| --- | --- |
| `no_assignee` | Assign the task to a capacity row of this iteration. |
| `assignee_not_in_iteration` | Add the assignee's profile to the iteration, or reassign the task. |
| `no_estimate` | Set a positive `effort_hours`. |
| `no_capacity` | Give the assignee's row productive capacity, or reassign the task. |
| `prerequisites_pending` | Wait for the delivery prerequisite to be Accepted, and merged on its `target_branch` when it names one. Read `delivery_holds` for the reason and next owner. |
| `predecessor_unscheduled` | Correct the predecessor first; this task follows it. |
| `not_placed` | Check the task's constraint dates and dependencies. |

Each `unscheduled` entry also carries two fields besides its reason. `dates_cleared: true` means the task held dates before this run and the run removed them, so its bar left the Gantt; correct the input its reason names and calculate again, and never restore them with a hand edit of its dates. `also` lists further reason codes that keep the task undated after its main reason is fixed. For example, `predecessor_unscheduled` with `also: ["no_assignee"]` means fix the predecessor and the task's own assignee. Clear every listed reason before you expect the task to be placed.

A task the calculation cannot place keeps the dates it already had. The preview and the result list it in `kept_dates` with the same reason codes as `unscheduled`, plus the `start_date` and `end_date` it kept; correct the input its reason names and calculate again. When the kept dates break a rule, the entry carries `date_rule` (`dates_inverted`, `outside_iteration` or `before_min_start_date`). No command sets a task's dates: change the input the rule names, such as the iteration's dates, the task's earliest start date or a dependency, and calculate again. A task with only one of its two dates has none to keep: it is in `unscheduled` with `dates_cleared: true` and `date_rule: dates_incomplete`. Kept dates are not committed as a baseline and do not occupy the assignee's row.

The preview and apply results may carry `idle_days`. For each assignee it lists the working days still idle before that assignee's last task. Each gap names the task that starts after it and a `reason`: `waits_for_prerequisite` (with `waiting_on`), `earliest_start` (with `earliest_start`), `fixed_dates` or `uninterrupted_slot`. Days covered by a task that keeps its saved dates are not counted as idle. Ready lower-ranked work already fills such days when it fits completely, without moving any placed task. Do not change priorities to fill these days; to shorten them, look at the named prerequisite, the earliest start date, or the assignment.

Postponed work is never scheduled and holds no capacity: its old dates free its assignee's days. A planned task that depends on postponed work, directly or through a summary, is not placed and is reported with the reason `predecessor_postponed` and a `waiting_on` list of the postponed tasks; its own causes are listed in `also`. Reactivate the postponed work, or change the dependency, to place it.

Plan readiness (`plan-readiness`) and the Gantt response list `inverted_dependencies`: each pair is a saved dependency whose saved dates start the dependent on or before its prerequisite's last day. Saved dates stay as they are until a schedule is applied, so the Schedule checkpoint stays `todo` with reason `saved_dependencies_inverted`. Preview the schedule, check that the preview shows the dependent after its prerequisite, then apply it. If the dependent is in the preview's `unscheduled` list (for example, because it is blocked), the preview cannot fix its order: correct that reason first, then preview again.

The calculation moves Planned leaves only. Active, Implemented, and Accepted tasks keep their dates and keep their place on their assignee's row.

### Start order and dates

The server refuses to begin a task with `schedule_missing` when it has no dates. Clear that by correcting a scheduling input and calculating again, as described in [plan-mapping-and-roadmap.md](plan-mapping-and-roadmap.md#keep-the-schedule-calculated). Never clear it by writing dates.

When the server advertises `schedule-follows-actuals-v1`, a calculated start date in the future does not hold work back:

- An agent may begin a task as soon as every dependency is Implemented or Accepted, every delivery prerequisite is Accepted (and, when it names a `target_branch`, observed merged there; under an iteration's merged-prerequisite policy every prerequisite, including plain ordering links, is evaluated this way), and the task is next in its queue. A merge-sensitive prerequisite is mapped as described in [plan-mapping-and-roadmap.md](plan-mapping-and-roadmap.md#map-a-prerequisite-that-needs-merged-code); the PM agent runs GitHub catch-up (`agent_run_github_catch_up`) on the prerequisite for a missing or unconfirmed merge observation, and retargets a wrong branch with `agent_retarget_delivery_dependency`, and a person with merge rights merges an accepted pull request.
- At the start, the server sets the task's start date to today and recalculates the planned work of the iteration. The tasks behind it, on its assignee's row and along its dependencies, move to the dates that now apply, earlier or later.
- At submit, the server sets the task's end date to today and recalculates again, so the assignee's next task moves up.
- Each moved task records why on its timeline. You do not preview or apply anything for these moves.
- Three things still hold a task back: an unfinished dependency (`dependency_<id>_unresolved`), an iteration that has not started (`iteration_not_started`), and a real earliest-start constraint (`min_start_future`). Use `min_start_date` or the assignment's not-before time when work must wait for a date.
- A task the calculation cannot place, for example one without an assignee, keeps the dates it had.

Without that feature, an older server holds a task until its calculated start date (`scheduled_start_future`) and moves dates only later, never earlier.

### Queued assignments after a change

A queued assignment is bound to the task version it was created for. The server reports a mismatch as `assignment_task_version_stale`, and the agent cannot start.

- A change of dates alone, from a schedule apply or from the automatic moves above, keeps a queued assignment valid when the server advertises `schedule-follows-actuals-v1`.
- A model-aware assignment is the exception: its routing evidence is bound to the exact task version. After its task's dates move, request a fresh routing preview and update the assignment.
- Treat any other edit as making it stale, unless the
  [safe list](#changes-that-make-issued-work-stale) names it. Cancel it and create
  a new one with the current task version; updating it does not rebind it.
- On an older server every date change also stales the assignment. Dispatch a task only after its schedule is applied, and re-create its assignment after each later apply that moves it.

### Changes that make issued work stale

Treat every edit of a task, its parents, project, iteration, milestones, people,
calendar or links, and every record added to them, as one that stops issued work,
unless the safe list below names it. Handing out work, such as a review after a
submission or the assignment of a planned task, is dispatch, not an edit. Issued
work is a running or queued assignment, or submitted work and its review. Once
stale, a running attempt cannot renew or submit, a queued assignment cannot start
and a queued review cannot record its verdict.

**Safe list.** These were observed, without enforced routing, to leave issued
work current. Treat anything not named here as unsafe:

- for a new task of its own: no parent, no subtasks, in no milestone, and no
  task waits for it. Until its first assignment you may add it, change it, make it
  wait for another task with `depends_on` and record its owner's approval and
  routing assessment; then make that first assignment. From then on it has issued
  work itself, and the rule holds for it as for every other task;
- applying the schedule, or publishing it with a rebaseline reason (for enforced
  routing and older servers, see
  [Queued assignments after a change](#queued-assignments-after-a-change));
- creating, editing or archiving a release;
- a project update.

With enforced routing, do not rely on this list: after an edit, read each issued
assignment back with
`GET /api/agent/tasks/{task_id}/context?assignment_id={assignment_id}` (no MCP
tool returns this), where `assignment_task_version_stale` in `blocker_codes`
means that it stopped.

Usual examples of the rest, with their reach. The table is not complete.

| Change | What goes stale |
| --- | --- |
| On the task: any edit, such as to its brief (criteria, other text, routing), title, estimate, priority, labels, assignee, earliest start or latest end date, or a new prerequisite (`depends_on`) | The issued work of this task. After a submission, a change of the title, a prerequisite or the brief's text (not of its routing alone) also voids the evidence: a new review cannot pass (`brief_evidence_stale`), so the reviewer returns the work. |
| On a parent task, at any level above (observed with title, brief, labels and a new `depends_on`) | The issued work of every subtask below it. Work that waits for the delivery of a finished subtask below cannot start or be accepted until that subtask is accepted again. |
| A document or pull request link added, edited or removed by hand ([what GitHub reports on a linked one](verification-rework-and-recovery.md#link-the-pull-request-when-it-opens) differs). Today also a request source linked to the task | The issued work of this task. |
| On the project: an edit of it, such as its name, description, status, target date or time zone | Today every task in every iteration of the project. |
| On the iteration: an edit such as its name or description, or an earlier end date | Today every task in the iteration. |
| On a person with a capacity row: a row added, edited or removed, time off, an absence, or an edit of their profile, such as its name, description or skills | Today every task in every iteration where that person has a row, whoever's work it is, also when the edit is made for another iteration or for days far from the work. |
| On a calendar: its name or holidays | Today every task in every iteration that uses the calendar, itself or through a person with a row in it. |
| Only the task's milestone, or a later iteration end date | A running or queued assignment is kept only when the server can prove that its ownership is unchanged. The task timeline then shows `task.execution_planning_window`, and the worker reads the task again before it renews or submits. Without that event, treat the assignment as stale. A queued review can go stale either way. |

The server refuses a subtask under running or submitted work and, while an
attempt runs, a new delivery prerequisite on its task and a capacity reduction on
the days of its work (`capacity_adjustment_in_use`).

**When to make such an edit.** Before you dispatch. Once work is issued, wait
until the affected runs have submitted and their reviews are recorded. A change
that cannot wait for a review can follow the submission: cancel each stale review
assignment and create it again. A later routing assessment comes just before the
dispatch that needs it, such as a review after a submission. A held merge approval
can also go stale (see
[Wait for the merge before acceptance](verification-rework-and-recovery.md#wait-for-the-merge-before-acceptance)).

**When it cannot wait for a run.**

1. Tell the worker to stop and keep its work.
2. Make the change.
3. Read the recovery list (`agent_list_recovery_tasks`) and requeue the task
   (`agent_requeue_recovery`) for the same worker with the task version, live
   assignment IDs, running run IDs and claim generation that the list shows. After
   a reassignment, name an agent of the new assignee. After a change of a
   profile's name or skills, the server can refuse to assign or requeue its agent
   (`runtime_acknowledgement_stale`) until the runtime acknowledges its handoff
   again.
4. The worker begins again and submits. After a new prerequisite, the restart
   waits until that one is done.

After an edit above a finished subtask whose delivery other work waits for, a
requeue is not enough. Tell those workers to stop,
[reopen the subtask](verification-rework-and-recovery.md#reopen-a-closed-prerequisite-whose-acceptance-is-stale)
(this stops their work), assign it as `rework` and have it accepted again. Then
requeue the runs and create the queued assignments again. Submitted work cannot
pass a new review (`brief_evidence_stale`): the reviewer returns it.

[Recover stale or inconsistent execution](verification-rework-and-recovery.md#recover-stale-or-inconsistent-execution)
has the conditions of a requeue.

### Choose a mitigation

Choose schedule mitigation in this order unless an accountable owner records a
different policy: first correct bad estimates, calendars, constraints, or
dependency data; then split executable scope or move optional work; then add or
reassign genuinely available capacity; then defer a lower-value outcome. While
work is issued, each of these edits waits for the time that
[Changes that make issued work stale](#changes-that-make-issued-work-stale) gives. Change
an externally relied-on scope/date/release commitment only as a last resort and
only after the commitment owner approves it durably. Never trade away required
acceptance, security verification, vacations, or dependency truth to make dates
appear feasible.

## Forecast elapsed time

A calculated schedule says which working days a task holds, not how long its
delivery takes. Keep four things apart, and never offer effort as a delivery
promise:

| Quantity | What it is |
| --- | --- |
| Productive effort | `effort_hours`, which capacity and the schedule consume |
| Reserved dates | The calculated whole working days. A row gives each working date to one task, so N planned tasks on one row reserve at least N days, however short they are |
| Elapsed work | Clock time in which a stage runs |
| Waiting | Clock time in which something is awaited and no stage runs |

A reserved date promises no completion on that day, and on a server that follows
actual starts a task may begin before it (see [Start order and
dates](#start-order-and-dates)). Report provider usage (tokens, quota, cost)
apart from time, and derive neither from the other.

Forecast a range with its assumptions, not a date:

1. **Count batches.** For a forecast, a batch is the work that gets one CI run
   (or the project's own check run) and one review together. This is a unit of
   counting, not a rule for how to deliver.
2. **Take recorded times.** For each stage, note the lowest and highest value of
   comparable finished runs, and how many there are: the same project and kind of
   work, the same supervision, and for preparation the same client, model and
   effort level. The stages are preparation (with any local qualification), CI,
   review (waiting for the reviewer included), merge, main checks, and deployment
   where the batch is deployed. Without an observation write "not observed". Do
   not use the figure of another runtime or kind of supervision in its place, and
   do not turn effort hours into minutes.
3. **Add up one batch:** preparation + review rounds × (CI + review) + (review
   rounds − 1) × fix + merge and main checks, and deployment where it applies. A
   fix is the preparation between two rounds. Work done side by side counts as its
   longest lane, work done in turn as its sum. The low end takes the low values
   and the fewest rounds observed, the high end the high values and the most
   rounds observed.
4. **Put the batches together.** Two overlap only where they share nothing. One
   reviewer, one supplier limit, one exclusive resource or merging one at a time
   makes one wait for the other. A batch that overlaps a merged one also needs
   the base refreshed, another CI run and a confirmation (see [Check the base
   before you merge](verification-rework-and-recovery.md#check-the-base-before-you-merge)).
5. **Name each delay apart:**
   - a result is ready and no client takes it up (closed client, session limit,
     nobody watching);
   - a supplier limit that several workers share holds them until it resets;
   - the reviewer is busy with other reviews (part of review time, and shown apart
     only where it was recorded apart);
   - a CI run waits in its queue before it starts.

   Compare supervised delivery (a coordinator or a person hands on each step)
   with autonomous delivery (agents take the next step from their queue) only
   where both were observed.
6. **State the forecast with its limits** in the [project
   update](verification-rework-and-recovery.md#publish-project-updates): the
   range, its assumptions, what would change it, and each part that is not
   observed and comes on top. The high end is not a ceiling.

Revise the forecast when a review round is added, a wait appears, or the
reviewer, worker or scope changes. Put the observed values in place of the
finished stages, keep ranges for the rest, and keep the earlier forecast with the
reason for the change. Where the server offers a delivery-time read, take the
recorded stage times from it. It leaves an unknown value empty, never zero, and
calls time with no recorded fact unexplained, not a wait.

### Worked example: two batches with equal effort

Example only: the figures are invented and are no rate of any model or project.
A working day has 8 hours and each row keeps 20 percent for other duties, which
leaves 6.4 productive hours. Each batch is four tasks of 2 hours, 8 hours of
effort, in one pull request, and a coordinator hands on each step.

- Batch A: worker 1 on runtime X and worker 2 on runtime Y take two tasks each,
  side by side. Each row reserves 2 working days, the same two.
- Batch B: worker 1 takes all four tasks. Its row reserves 4 working days.

Recorded in comparable finished work, in minutes:

| Observed | Low to high | From |
| --- | --- | --- |
| Preparation of one task, runtime X | 15–30 | 6 tasks |
| Preparation of one task, runtime Y | 30–45 | 4 tasks |
| One CI run with its queue | 30–40 | 8 runs |
| One review round, reviewer free | 20–60 | 7 rounds |
| One review round, reviewer shared and busy | 120–180 | 3 rounds |
| One fix between two review rounds | 20–30 | 3 fixes |
| Merge and main checks of one batch | 30–40 | 5 batches |
| Review rounds of one batch | 1–2 | 5 batches |
| A ready result until someone takes it up | not observed | none |

The reviewer of batch A is free, the reviewer of batch B is busy:

| Forecast | Batch A | Batch B |
| --- | --- | --- |
| Preparation | 60–90 (the longer lane: worker 1 has 2 × 15–30 = 30–60, worker 2 has 2 × 30–45 = 60–90) | 60–120 (4 × 15–30) |
| CI, 1 to 2 runs | 30–80 | 30–80 |
| Review, 1 to 2 rounds | 20–120 | 120–360 |
| Fix, 0 to 1 | 0–30 | 0–30 |
| Merge and main checks | 30–40 | 30–40 |
| Ready results until taken up | not observed | not observed |
| Total | 140–360, plus what is not observed | 240–630, plus what is not observed |

A reserves 2 working days and B reserves 4, yet both forecasts count hours. This
is no contradiction: the calendar gives each working date of a row to one task,
while the forecast counts the minutes until the batch is merged, checked and
accepted, and neither promises completion on the same day. The effort is equal.
B's range is higher mostly because its reviewer is busy, and also because one
worker prepares all four tasks in turn. The example has one review of each whole
batch; where members are reviewed on their own first, or an integration step
combines them, add those as stages.

Revision: the first review of batch B asks for changes after 285 minutes
(preparation 100, one CI run 35, one review round 150). Still to come are one fix
20–30, one CI run 30–40, one review round 120–180, and merge and main checks
30–40, together 200–290; no third round was observed. The revised forecast is
485–575 minutes, plus what is not observed. It replaces 240–630; keep both.

### Record forecast against observed

When the work is accepted, compare it with the forecast and put the record in the
final project update of [Close a
release](verification-rework-and-recovery.md#close-a-release), or, outside a
release, in the update that reports the delivery.

- Compare stage by stage, and preparation by worker or profile.
- A value nobody recorded is `unknown`, never zero and never copied from the
  forecast. Its difference and cause are then `unknown` too.
- Give a cause only with its evidence, and say what to measure next.

```text
Batch:                      Supervision:
Effort planned:             Reserved dates:             Actual dates:
Forecast (date, assumptions):
Revised (date, reason):
| Stage or wait, worker | Forecast | Observed | Difference | Cause and evidence | Measure next |
Whole batch, until merged, checked and accepted (forecast, observed):
Provider usage by worker (not a time):
```

Batch A of the example, in minutes. Supervision: coordinator. Effort planned 8
hours, 2 working days reserved on each row.

| Stage or wait, worker | Forecast | Observed | Difference | Cause and evidence | Measure next |
| --- | --- | --- | --- | --- | --- |
| Preparation, worker 1 (beside worker 2) | 30–60 | 40 | within | – | – |
| Preparation, worker 2 (the longer lane) | 60–90 | 130 | 40 above | A local check failed and was fixed before submission (run record) | Local qualification apart from preparation |
| CI, 2 runs | 30–80 | 75 | within | – | – |
| Review, 2 rounds | 20–120 | 90 | within | Second round: one criterion was not proven (verdict) | – |
| Fix, 1 | 0–30 | 25 | within | – | – |
| Merge and main checks | 30–40 | 35 | within | – | – |
| A ready result until taken up | not observed | unknown | unknown | unknown | When each result was ready and when it was taken up |
| Unexplained | not forecast | 65 | not forecast | unknown: nothing was recorded | The same two times |
| Whole batch, until merged, checked and accepted | 140–360 | 420 | 60 above | Worker 2's preparation, and 65 minutes of unknown cause | – |

Recorded stages add up to 130 + 75 + 90 + 25 + 35 = 355 minutes, since worker 1's
40 ran beside worker 2's 130. The other 420 − 355 = 65 minutes are unexplained.
Provider usage, apart: worker 1 reported it; worker 2 sent no report, so it is
`unknown`.

## Add urgent work during an active iteration

Add the work and change nothing that the
[safe list](#changes-that-make-issued-work-stale) does not name.

1. **Confirm the decision and your rights.** Record who wants this work ahead of
   the plan, and who owns the commitments it may move: the committed dates and the
   release. Scheduling needs planning write access. A worker or reviewer gets `403`
   and hands the request to the PM.
2. **Create the task complete:** brief, effort, priority, the
   [agent and capability labels](intake-planning-and-task-briefs.md#decompose-accepted-work),
   and as assignee an existing capacity row of an eligible agent's profile. Keep
   it a task of its own, as the [safe list](#changes-that-make-issued-work-stale) describes. When it needs
   a parent or a milestone, create it there only while no issued work is on or
   below that parent, and none waits for the parent, a task above it or the
   milestone, directly or through other tasks. Treat edits of parents, the
   project, the iteration, people and calendars as stopping issued work, also
   edits made for another iteration.
3. **Preview, then apply.** Call `agent_preview_schedule` and read the moved
   dates, `unscheduled` and `capacity_issues`; a preview succeeds even when it
   lists an issue. Then call `agent_apply_schedule` with that preview's
   `expected_task_versions` and `expected_input_digest`. A `409` about changed task
   versions or inputs means someone edited meanwhile: preview again. Work in
   progress keeps its dates; planned tasks can move.
4. **Add it to the release.** Read the release, then send
   `PUT /api/releases/{release_id}` with all its `task_ids` and the new one. The
   list replaces the saved one, so a task you leave out is removed. No MCP tool
   does this.
5. **Handle the commitments.** The agent apply saves calculated dates
   (`start_date`, `end_date`), not committed ones (`baseline_start_date`,
   `baseline_end_date`), and it goes through even with
   `committed_capacity_exceeded`: the new dates add work on days already committed.
   Decide with the commitment owner: give the new task later days (its
   `min_start_date`, before you assign it), defer other work, or rebaseline.
   Deferring or editing other work is not on the
   [safe list](#changes-that-make-issued-work-stale): time it as said there. To
   rebaseline:
   - Preview with `POST /api/iterations/{iteration_id}/schedule/preview` and
     `{"rebaseline_reason": "..."}` that names the addition (at least 8
     characters).
   - Before you publish, read the committed dates of every unfinished task of the
     iteration, running and submitted ones included
     (`GET /api/iterations/{iteration_id}/tasks`, which nests subtasks under
     `children`), and keep them: publishing replaces them. Compare them with the
     dates in that preview, which also nests subtasks and can date a parent that
     has no commitment of its own. Publishing can commit each of these tasks
     anew, not only the new one or those that this calculation moves. Today
     neither the preview nor the publish answer lists the commitments that change.
   - Give the commitment owner every commitment that would change. A PM agent
     publishes only with the owner's recorded approval of these changes. That the
     server may accept its key is not an approval.
   - Publish with `POST /api/iterations/{iteration_id}/schedule` and the same
     reason. A person uses **Calculate schedule** and then **Apply schedule** on
     Plan.
   - When the preview still exceeds capacity or the publish is refused, do not
     work around it. Take only a [remedy](#a-task-without-execution-dates) that the
     owner agrees to, or report that the work does not fit. Check a remedy against
     the safe list too. Finished work that is not yet accepted can still hold the
     days.
6. **Check it before dispatch.** Read again: the task has `start_date` and
   `end_date`, the release lists it, and nothing blocks it (`unscheduled`, task
   actions, delivery prerequisites). Check the agent with the
   [routing preview](#route-exact-actor-and-model-bindings), where the server
   offers one, and the [reviewer check](#check-reviewer-feasibility), which needs
   a routing assessment of the task as it is now: moved dates make an earlier one
   old. A reviewer without a capacity row can fail that check
   (`capacity_owner_missing`), and adding a row stops issued work:
   choose one with a row, or time it.
   - An agent works on one task at a time. While its task runs, both reads answer
     `current_work_conflict`. Work only queued for it, or a review queued for the
     reviewer, makes the reviewer check answer that too. The check is then
     `blocked`, not `eligible`.
   - Without enforced routing the server still accepts the assignment. When that
     code is the only blocker, because work already running or queued has only to
     finish, queue the assignment although the check is not `eligible`: the agent
     can begin it after its current task, and independent review is checked again
     on submission.
   - With enforced routing the server refuses to assign an agent whose task is
     running (`routing_selection_ineligible`): assign after it has submitted.

   Nothing starts by itself. Give the urgent assignment the lowest `queue_rank` so
   that it is next among normal work. To start sooner, give it to another eligible
   agent, or let the responsible person decide to
   [postpone](#stop-work-by-postponing-it) the running task, which stops it and
   can stop work that waits for it.
7. **Report** in a [project update](verification-rework-and-recovery.md#publish-project-updates):
   the addition and why, who decided and who approved, each committed date that
   changed (before, from the dates you kept, and after), the release, and what
   happens next.

### Worked example: an urgent fix while two agents work

Example only. Release "Version 1.2" holds three tasks. Agent A works on "Show the
booking time" until 5 April. Agent B works on "Export the guest list", begun
early: dated 1 to 5 April, still committed for 6 to 8. "Send a booking reminder"
follows on A's row, committed for 6 to 8 April. The product owner asks for "Fix
the confirmation link" ahead of the reminder.

1. The PM creates the task: one day, priority 1, a complete brief, the labels,
   A's existing capacity row.
2. The preview puts the fix on 6 April, moves the reminder to 7 to 9 April and
   lists `committed_capacity_exceeded` for 6 April. The apply answers `409`,
   because someone re-estimated a planned task meanwhile. The PM previews again
   and applies; both running attempts renew as before.
3. The PM sends the three task IDs of the release and the new one, and reads back
   four.
4. The PM previews the publication with "Added urgent fix of the confirmation
   link", reads the committed dates of the unfinished tasks and compares. Besides
   the first commitment of the fix, two would change: the reminder's (6 to 8 April
   becomes 7 to 9) and that of B's running export (6 to 8 becomes 1 to 5), though
   this calculation does not move the export. A's running task has the same
   committed and calculated dates. The product owner, who owns these dates,
   approves both changes, and the PM publishes with that reason.
5. The PM reads the fix again: dated 6 April and listed in Version 1.2. With a
   current routing assessment, the reviewer check answers `blocked` with
   `current_work_conflict` and nothing else, because A is still on its task.
   Routing is not enforced here, so the PM queues the fix for A with the lowest
   `queue_rank`; A can begin it after submitting. Had the choice been B, which
   runs in another client, the PM would have put the task on B's row in step 1 and
   read B's role, tools and capacity in the routing preview before assigning.
6. The project update says: "Added the confirmation link fix to Version 1.2 on the
   product owner's decision and approval. The reminder is now committed for 7 to 9
   April (was 6 to 8), and the guest list export, begun early, for 1 to 5 April
   (was 6 to 8). A takes the fix after its current task."

## When a Transition Is Refused

A refused start names the nearest cause. Find the first cause before you act, so
you fix the task that is actually stuck.

1. **Find the root before acting.** Read the task's delivery dependencies
   (`agent_list_delivery_dependencies`, `GET /api/tasks/{task_id}/delivery-dependencies`):
   each edge gives `ready`, `reason` and, when it is held, `hold.next_owner` and
   `hold.next_action`. Read its allowed actions (`agent_get_task_actions`,
   `GET /api/tasks/{task_id}/actions`): each action lists its blockers by `code`.
2. A refusal such as "dependency is not complete" names only the nearest task.
   The `dependencies_incomplete` blocker of `start_manual` in the actions read
   carries `root_blocker` (`task_id`, `title`, `code`, `message`, `next_action`),
   and a refused status change appends the same task to its message as "Root
   blocker: task ...". It is the first task along the dependency chain that is
   blocked for its own reason: a canceled, blocked, postponed or deferred task, a
   delivery hold, or missing dates (`execution_dates_missing`). Act on that task
   first; do not read each task in the chain. When no task in the chain has its
   own reason, the root is the incomplete task itself, with the code
   `dependency_not_complete`.
3. Fix the root with the step it names, then read the dependent task again. Do
   not retry the refused change unchanged. A closed prerequisite whose acceptance
   is stale is reopened with the command in its hold (see [Reopen a closed
   prerequisite whose acceptance is stale](verification-rework-and-recovery.md#reopen-a-closed-prerequisite-whose-acceptance-is-stale)).

### Task updates refuse dates

A task update that names `start_date` or `end_date` is refused with `409
dates_set_by_scheduler`, and the task stays unchanged. The scheduler owns both
dates. This covers `PUT /api/tasks/{task_id}`, the iteration batch update, Gantt
changes, the agent patches (`PATCH /api/agent/tasks/{task_id}` and
`PATCH /api/agent/planning/tasks/{task_id}`) and the MCP tools `agent_patch_task`
and `agent_patch_planning_task`. The refusal fires when the key is present, even
when the value matches the saved date, so leave both keys out. Its next step is
the schedule route: correct the input that keeps the task undated, then preview
and apply the schedule (`POST /api/iterations/{iteration_id}/schedule`, MCP
`agent_apply_schedule`). Use `min_start_date` and `max_end_date` for a real
constraint.

### A task without execution dates

A planned task without dates cannot be started by an agent or by the status
route: the server answers that execution dates must be scheduled, and the agent's
begin names `schedule_missing`. Dates are calculated, never written (see
[Schedule and re-read](#schedule-and-re-read)), so give the task what the
calculation needs and calculate again.

1. Read the preview's `unscheduled` entry for the task and correct its reason:
   an assignee on a row of the iteration, a positive `effort_hours`, capacity.
   While work is issued, check the correction against the
   [safe list](#changes-that-make-issued-work-stale).
2. Run the schedule for the task's iteration: `agent_preview_schedule`, then
   `agent_apply_schedule`, as above. The agent apply runs without a baseline: it
   succeeds, writes the calculated dates and lists any `capacity_issues` in its
   result, so read them after every apply. A person uses **Calculate schedule**
   and then **Apply schedule** on Plan; Apply is
   `POST /api/iterations/{iteration_id}/schedule`. Only that REST route commits a
   baseline, and only it answers 409 while an input of the iteration is broken.
3. When that 409 has the code `shared_capacity_overallocated`, check
   `iterations[].closable` first: a closable iteration has finished work and
   still holds capacity rows. Close it with `POST /api/iterations/{iteration_id}/close`
   and `X-Expected-Revisions: {id: revision}`, using the `revision` from the
   issue, then preview the schedule again. `released_hours` on close counts only
   the effective percentage on the remaining dates, so rows already lowered by
   dated adjustments release `0.0`. Otherwise a profile is
   allocated beyond its available capacity on days that more than one iteration
   shares. `capacity_issues` lists every issue found, not only the first. For this
   code each issue carries `profile_id`, `profile_name`, `dates`, `date_ranges`
   (consecutive overloaded days merged) and `iterations` (the iterations that
   share that profile on those days, with their dates and
   `availability_percent`); `hidden_iteration_count` counts iterations of
   projects you cannot read. The agent preview and apply results list the same
   `capacity_issues` without refusing. Reduce the allocation in one of those
   iterations or move its dates, then calculate the schedule again. The refusal
   of the start itself may name this blocker, with the profile, days and
   iterations, instead of asking for a new calculation. Read
   `GET /api/team-member-profiles/{profile_id}/capacity` with `start` and `end`
   when you need the hours for those days.
4. When that 409 has the code `committed_capacity_exceeded`, the commitments
   that this publish would save exceed the person's productive capacity on the
   listed days. The publish either adds overflow on those days or adds to a day
   that was already over. The issue carries `profile_name`, `dates`,
   `date_ranges`, `iterations`, and `tasks` (the tasks committed on those days,
   with `baseline_start_date`, `baseline_end_date`, `effort_hours` and
   `iteration_name`); `hidden_task_count` counts tasks in projects you cannot
   read. Before you change a row or a date, compare the iteration's start and end
   dates with today in the project's time zone (or its calendar's, when the
   iteration has no project time zone), which is the date the check uses.
   For an iteration in progress, the check starts at today's date in the project's
   time zone, which can differ from your own date (just after midnight UTC, for
   example, the project may already be on the next day). A listed day that is
   already past where you are may still be today for the server. Days before
   today are never checked again, so once the project's date moves past a listed
   day it no longer refuses; wait for that and preview again. For an iteration
   that has not started, every day from its start is checked and waiting does not
   help; an iteration that has ended checks no day. Then choose a remedy and
   preview again:
   - Move the new work to other days, for example with an earliest start date.
   - Publish with `{"rebaseline_reason": "..."}` (at least 8 characters) so that
     already committed tasks take their new dates. Before you publish, read and
     compare the committed dates of the unfinished tasks and get the commitment
     owner's recorded approval for every one that changes, as in step 5 of
     [Add urgent work during an active iteration](#add-urgent-work-during-an-active-iteration).
   - Accept (close) resolved work that still holds those days.
   - Raise the person's availability on those days.

   Closing a finished iteration does not help here, because its rows add capacity
   and its closed tasks already count nothing. Overflow that predates the publish
   and is not increased by it does not refuse. It is listed as the advisory
   `committed_capacity_preexisting`. The REST schedule preview
   (`/api/iterations/{id}/schedule/preview`) and the agent schedule preview
   (`agent_preview_schedule`, `POST /api/agent/planning/iterations/{id}/schedule/preview`)
   run the same check as the publish and list `committed_capacity_exceeded` and
   `committed_capacity_preexisting` in `capacity_issues` without refusing.
   `workchord-iteration dispatch` holds a lane on saved-commitment overflow with
   `committed_capacity_exceeded`, and its `capacity_hold` names the profile, the
   days, the iterations and the tasks; `shared_capacity_overallocated` there
   means allocations, not commitments, exceed the day.
5. A person can change a scheduling input of the task through the iteration batch
   update (`POST /api/iterations/{iteration_id}/tasks/batch-update`; send
   `expected_revision`; it has no agent tool). It calculates the schedule again
   without committing a baseline, so it can place the task while Apply schedule is
   refused for shared capacity. It recalculates every planned task of the
   iteration, so other tasks can move: say so in the rationale and re-read the
   plan afterwards. It takes inputs such as `assignee_id`, `effort_hours` and
   `min_start_date`. An item that names `start_date` or `end_date` is refused
   (see [Task updates refuse dates](#task-updates-refuse-dates)); the scheduler
   places the task.
6. `start_manual` and `resolve_manual` skip the dates requirement, because
   they record work a person executes and never reschedule anything. They need a
   human identity (`human_execution_required` for an agent) and no live agent
   assignment, so use them only to record work a person does or did; they are
   not a way to start agent work.

## Supervise Delivery

Use Tasks, Pipeline view as the delivery control view. Each eligible task appears
in one stage. Read a stage at a time with the
[paginated Pipeline](api-and-mcp.md#read-the-pipeline). The stage names, what each
means, and the one PM action for each are in the "Agent pipeline stages" table in
[workflow-and-names.md](workflow-and-names.md); people see the same names on
Tasks, Pipeline view. Agents never pick work from a stage: a task moves past
Ready to assign only through an exact agent assignment.

Give each job one watcher for its lifetime. Record the instance, job or run ID,
candidate revision where applicable, watcher handle and last observed state.
Reuse the existing queue, process or provider watcher after a restart. If its
owner has stopped, reconcile the job once and transfer observation to a
single replacement. Keep this record outside prompts and public task prose.

Use completion or change notifications when available. Otherwise let that
watcher poll with bounded backoff, respecting server retry times, lease
deadlines and job timeouts. Wake the coordinator on a transition, failure,
deadline or decision. Report the changed evidence, next action and owner.
Collect completed receipts immediately, even while all execution slots are
busy. When a prerequisite clears, re-read the queue and dispatch eligible work
as soon as its assigned worker has capacity.

Where the iteration CLI is installed, use `workchord-iteration wait` as that
watcher. Name every task, iteration, pull request, process and result file
the next decision depends on in one call. Reuse one `--state` file for the
same set of watches so a change between two calls is still reported. The
result lists only the fields that changed. A timeout reports
`"changed": false`; call the same command again without re-reading logs,
queues or provider status in between. Do not sleep, print the time or poll a
terminal to pass time.

Read WorkChord state with `workchord-iteration api`, and select rows and
fields with `--where` and `--fields` instead of loading a full list. The
command only reads. Make every change through its authorized role endpoint.

Keep the coordinator's working context small. Rely on recorded state, such
as the journal, reservations and wait baseline, rather than on conversation
history. Give a bounded job to a short-lived helper and keep only its
summary. Start a separate question from a short brief of the current state.

A "not blocking" remark that names a gap in a criterion is not [optional
hardening](verification-rework-and-recovery.md#classify-each-finding): have the
gap closed before the submission.

Before routing a submitted candidate for review, check that the reviewer can
open its criterion evidence and delivery links. Supply the applicable project
review policy, verification assignment type and authenticated contributor
run-to-artifact links from authorized reads if the worker could not see them.
Identify any missing evidence and who can supply it. First [check for
leftovers](#check-for-leftovers) of the worker.
If a review returns to the same decision a second time, route one consolidated
set of cases to the assigned worker and keep the independent reviewer. After a
second formal rejection, [decide before another
round](verification-rework-and-recovery.md#decide-before-another-round) first.

For executing work:

1. Read the task and merged timeline.
2. Read the durable assignment and current-work state when supported.
3. Read claim actor and expiry, task version, current and recent runs, last run event, artifacts, commit or PR links, and run terminal state.
4. Compare all states. Flag running run without live claim, active task without an owner, resolved task with running run, expired claim with active execution, disabled actor holding work, or multiple current runs.
5. Read the worker's blocker or discovery evidence before modifying the plan. A `plan_gaps` list in a worker's checkpoint event, or a plan note in a reviewer's result, names planning you left unfinished: a missing assignee, missing dates, a missing reviewer, or a missing milestone. Where the [safe list](#changes-that-make-issued-work-stale) covers the fix, as when applying the schedule gives the missing dates, make it in the same control-loop pass; the worker continues meanwhile. Hold any other edit, such as of an assignee or a milestone, until the time that [Changes that make issued work stale](#changes-that-make-issued-work-stale) gives for it.
6. Let healthy work continue. Avoid noisy PM events that obscure worker checkpoints.
7. Page the complete verifier or recovery collection with its opaque cursor before choosing an intervention; restart on snapshot drift.
8. Use explicit reassign, recovery, or rework actions when supported. To stop work that may resume, postpone the task (see [Stop Work by Postponing It](#stop-work-by-postponing-it)); cancel an assignment only to replace it, and cancel a task only when its work will never be done. Under supervised v0, stop additional dispatch and ask the human recovery owner to reconcile the separate claim, run, and task states.
9. Re-read pipeline and affected task after intervention.
10. After each merge, run GitHub catch-up, re-read the task and check its current verdict before reporting acceptance. A task whose reviewer holds a merge approval stays Implemented until the reviewer closes it; report it as waiting, and tell the reviewer when WorkChord records the merge. WorkChord closes a person's or operator's approval itself when it verifies the merge. Follow up on a missing review or open prerequisite (see [Move Tasks Through Their Statuses](verification-rework-and-recovery.md#move-tasks-through-their-statuses) and [Wait for the merge before acceptance](verification-rework-and-recovery.md#wait-for-the-merge-before-acceptance)).

### Dispatch dependents that need merged prerequisites

When an iteration requires merged prerequisites (see [Require merged prerequisites for a whole iteration](plan-mapping-and-roadmap.md#require-merged-prerequisites-for-a-whole-iteration)), `workchord-iteration dispatch` starts a dependent only from the target base branch, and only after every prerequisite is independently accepted and its merge into that branch is verified and contained in the current base head. A stack approval is preparation only. A held lane shows `delivery_holds` and `next_owner`; do not retry until that owner resolves it.

- Set `require_merged_prerequisites = true` under `[dispatch]` in the instance profile, so that a server without the policy holds dependent work instead of starting it. The command also holds when the iteration's `prerequisite_repository` is not the dispatch repository.
- If consumption reports `Reconcile before launch`, or a resumed lane names `next_owner = "worker"`, the run is preserved. Pause it and reconcile with the prerequisite owner. Do not cancel it.
- When authorizing publication for such a run, copy the lane's `source.prerequisite_merges` into the authorization as `prerequisite_merges`, and run the supervisor with `WORKCHORD_ADMIN_API_KEY` available in the coordinator's process, so that publication holds if the prerequisites change. A PM agent does not hold that credential; hand the step to the coordinator.

Never edit worker-produced artifacts, finish the worker run, or transition active work merely to make the board look consistent. Treat push notifications as hints and refetch authoritative state before acting.

### Start on an accepted prerequisite

A prerequisite that is accepted and awaiting its merge (a reviewer's non-closing
approval of its current candidate) lets dependent work start, including through a
delivery prerequisite without a target branch, but only when an agent verifier gave
the approval (`merge_approval.approver_kind` is `agent`). On a person's or an
operator's approval (`person` or `operator`), the dependent starts once the merge
is verified and the prerequisite is closed. The worker branches from the
prerequisite's approved head; the start is recorded, and the dependent is accepted
only after every prerequisite closed. "Prerequisite acceptance changed" on the
board means that approval was withdrawn or replaced: the worker rebases on the
prerequisite's current candidate before submitting. Iterations that require merged
prerequisites still wait for the merge. When a person's or operator's approval
cannot close after the merge, the task timeline shows `held_acceptance_close_refused`
with the refusal code; the code is `held_acceptance_close_failed` when the close
failed unexpectedly (nothing was changed, and a later merge observation retries).
Hand a refused close to a person to review again.

## Restart Session-Limited Agents

Short session limits of a harness (for example five-hour windows) are not planned
as quota. When a harness stops an agent at such a limit, the agent reports
`session_limited_until` with its measurement and stops. Read it on the actor
entries of `GET /api/supplier-accounts` (`agent_get_supplier_quota`). At that time,
restart the agent's runtime and resume its assignment; if its lease expired,
release the work and assign it again. Do not reassign the work to another agent
only because of a session limit, and do not count the wait as a blocker. The next
measurement without the field clears it.

## Stop Work by Postponing It

Cancelling a task is terminal. To stop planned, active or resolved leaf work that may resume, postpone it instead. Either one is an edit that the [safe list](#changes-that-make-issued-work-stale) does not name: besides the task's own work it can stop other issued work, so first tell those workers, as in [When it cannot wait for a run](#changes-that-make-issued-work-stale).

1. Read `agent_get_task_actions` and take the claim generation, the running run IDs and the live assignment IDs from it.
2. Call `agent_postpone_task` with the current `expected_version`, a `reason`, `requirements` (each `predecessor_accepted`, `date`, `owner_decision` or `linked_resolved` with its target) and, when anything is live, `expected_claim_generation`, `expected_running_run_ids` and `expected_live_assignment_ids`. A changed ownership tuple is refused with `execution_ownership_changed`; read again and decide. A requirement that can never hold or already holds is refused.
3. The server cancels the live assignments of every purpose, ends the running runs with their recorded profile, releases the claim, and records `task_postponed` and `execution_released` on the timeline. It keeps the brief, progress, evidence and dates.
4. Postponed work leaves the ready queue, the pipeline's needs-definition list, scheduling, capacity, readiness and verifier selection, and a new assignment for it is refused (`task_postponed`). Read it with `agent_get_task_postponement` or list it with `workspace_list_project_tasks` and `status: "postponed"`.

Work resumes by itself, to `planned` (or to `resolved` when it was postponed after resolution), when every requirement is met, and the `task_reactivated` timeline event (webhook `task.reactivated`) reports it. Only the workspace owner records an `owner_decision` requirement; an agent never does. To resume sooner, call `agent_reactivate_task` with the current `expected_version` and a `reason`. Only the project's PM agent, a project manager or an operator postpones or reactivates; a worker or reviewer is refused with `postpone_decider_required`. Each tool also takes `idempotency_key`, `rationale` and `correlation_id`.

## Coordinate a Maintenance Window

An operator may announce a coordinated maintenance window for a release. While a window is announced or in progress, the server refuses every new start with `maintenance_window_admission_closed` (HTTP 409). Work that already holds a live claim keeps renewing and submitting. You can still plan and queue work, but nothing begins until the window closes.

1. Read `GET /api/agent/me/maintenance-windows/current`. It shows the window, its planned end, `pm_notice_required`, and `pm_notice_recorded`. Its `my_live_claims` lists only your own live claims, so a PM normally sees none.
2. If `pm_notice_required` is true, record your receipt with `POST /api/agent/me/maintenance-windows/{window_id}/notice-receipt` using your own key. A receipt says only that you were told; it does not admit any claim. Receipts are accepted only while the window is `announced`; otherwise the server refuses with `maintenance_window_state_conflict`.
3. Use the [paginated Pipeline](api-and-mcp.md#read-the-pipeline) to inspect running and claimed work. Page the executing and recovery-required stages as needed and read each run's owner with `GET /api/agent/runs/{run_id}`. Tell every run owner on your team about the window and its planned end. Each owner must acknowledge its own live claim with `POST /api/agent/me/maintenance-windows/{window_id}/acknowledge` using its own credentials.
4. Do not treat your notice receipt or a missing acknowledgement as consent for any claim. The window protects only the claims whose owners acknowledged it. The operator cannot begin the window while any live claim lacks its owner's acknowledgement (`owner_acknowledgement_missing`). An owner that did not acknowledge finishes its work before the window begins; the operator decides whether to wait or cancel the window.
5. Dispatch resumes after the window closes. Re-read the queue and the assignment before you assign new work.

## Complete Phase Contracts

### Phase 6: Route, assign, order, and schedule

**Preconditions**

- Require a definition-ready leaf task and configured iteration capacity.
- Confirm the operating mode and available dispatch surface.

**Required reads**

- Read task, versions, dependencies, readiness, capacity recommendations,
  profiles, weaknesses, capacity, workload, vacations, actor roster,
  assignments, iteration, calendar, and Gantt. For model-aware routing, also
  read the current assessment, policy, catalog/bindings, exclusions, and fresh
  routing preview.

**Allowed mutations**

- Set the iteration capacity assignee, constraints, and deliberate planning fields.
- Create or change exact actor assignments only through advertised v1 commands;
  require a fresh version-bound preview for model-aware selection and every
  routing-relevant reassignment.
- Schedule the selected iteration and update queue order with optimistic concurrency where supported.

**Exit and postcondition checks**

- Re-read task, capacity owner, actor/binding dispatch, routing snapshot, queue,
  dates, readiness, Gantt, workload, and target risk.
- Confirm each task is start-ready, explicitly waiting, or returned to definition with exact blockers.
- Re-read `plan-readiness`: `tasks_without_assignee`, `tasks_without_effort`,
  and `tasks_agent_without_capacity` are `0` and the `schedule` checkpoint is
  `done`. Otherwise report "n of 6" with the blocking checkpoint, its reason
  codes, and the next owner.
- Confirm every execution assignment names the task's assignee as its team
  member and carries a reviewer profile.
- Confirm that each lane that runs beside others knows its [own
  resources](#give-each-lane-its-own-resources), and that every exclusive resource
  has one named user.

**Evidence and stop rules**

- Record the distinction between capacity advice and exact routing, assessment
  and preview versions, candidate exclusions, adequacy/cost choice, confidence,
  capacity impact, actor/binding and reviewer, queue rank, schedule decisions,
  and blockers.
- Stop on stale task/assessment/preview/binding state, no eligible candidate,
  overload without mitigation, missing exact assignment support, incompatible
  actor, unresolved dependency, or unexplained schedule violation.

### Phase 7: Supervise delivery

**Preconditions**

- Require a recorded dispatch and known execution owner.

**Required reads**

- Read pipeline, task/timeline, assignment, claim, run detail, progress, artifacts, blockers, and project/iteration risk.

**Allowed mutations**

- Use the bounded assignment/recovery command whose receipt and server-generated timeline event record the PM decision or escalation.
- Re-plan PM-owned fields only after recording the reason and coordinating with the current owner, and while work is issued only as [Changes that make issued work stale](#changes-that-make-issued-work-stale) says.
- Use audited reassign, recovery, or rework commands when supported, and postpone work that must stop but may resume. Cancel a task only when its work will never be done.

**Exit and postcondition checks**

- Re-read all affected execution dimensions and pipeline placement.
- Leave exactly one accountable next owner and no silently abandoned active work.
- Leave no unfinished background job and no unrecorded resource behind a hand-in or
  a stopped attempt, as in [Check for leftovers](#check-for-leftovers).

**Evidence and stop rules**

- Record observed state tuple, last progress time, recovery or wait decision, affected IDs, and next review trigger.
- Stop on inconsistent ownership, missing fence/recovery support, ambiguous terminal mutation, or a security/access blocker.
