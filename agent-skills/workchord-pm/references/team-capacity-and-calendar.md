# Team, Capacity, and Calendar

Use this reference to create a feasible execution timebox and staff it with reusable profiles plus iteration-scoped capacity.

## Contents

- [Create the outcome and timebox](#create-the-outcome-and-timebox)
- [Configure calendars and iterations](#configure-calendars-and-iterations)
- [Prepare the team for the plan](#prepare-the-team-for-the-plan)
- [Configure reusable profiles](#configure-reusable-profiles)
- [Create iteration capacity rows](#create-iteration-capacity-rows)
- [Read the live routing inventory](#read-the-live-routing-inventory)
- [Review capacity and workload](#review-capacity-and-workload)
- [Change capacity over dates](#change-capacity-over-dates)
- [Complete phase contracts](#complete-phase-contracts)

## Create the Outcome and Timebox

1. Select an initiative only when several projects contribute to one strategic goal.
2. Create or select one accountable project for the outcome. Where operating
   teams are required, supply an existing `team_override_id` for a standalone
   project. With an initiative, set `initiative_id` to inherit its operating
   team. Supply `team_override_id` as well when the project needs a different
   team. If the initiative has no usable team, ask its owner to resolve it or
   select an explicit project team.
3. Re-read `effective_team_id`, `effective_team_source` and `team_revision`.
   When updating an initiative link or a project override, send that revision
   as `expected_team_revision`. Set `team_override_id` to null to restore a
   valid initiative team's inheritance. Supply a team override when detaching
   a project that would otherwise lose its team.
   Set `owner_profile_id`, `status`, `start_date`, and `target_date` on the
   project. Projects, Roadmap view draws a project's bar from its
   start and target dates, or else from its dated milestones; a project with
   neither has no bar. Use `planned` until just before the first dispatch, then `active`; a later edit of these fields [stops issued work](assignment-scheduling-and-delivery-control.md#changes-that-make-issued-work-stale).
   Set health through project updates. The agent contract has no initiative
   command: select an existing initiative, or ask a person to create one.
4. Create milestones for intermediate outcomes through
   `agent_create_project_milestone` or the matching agent-planning REST route,
   each with a `target_date`; use a release record only for a shipping or
   rollout boundary. When no date is committed yet, fill the target date from
   the calculated schedule after you apply it.
5. Create a real iteration for executable work. Link it to the project when the timebox is project-scoped.
6. Keep cross-project work in an unscoped iteration only when the operating model intentionally shares capacity.
7. Re-read project, milestone, release, and iteration IDs before attaching tasks.

Do not use a task as a substitute for a project update, milestone, release, or iteration. Do not place unclear requests directly into an iteration.

## Configure Calendars and Iterations

### Calendar sequence

People manage the work calendar in Settings → Work calendar, iterations and iteration capacity in Plan, and agents and the model catalog in Team. To connect an agent, use Team → Connect an agent.

1. Read existing calendars before creating one.
2. Select the correct year, weekend-day indexes (`0` for Monday through `6` for Sunday), holidays, and shortened days.
3. Import public or CSV holidays only through the supported import surface; inspect imported, skipped, and error counts.
4. Query working days across the proposed iteration dates. On servers advertising `annual-calendar-coverage-v1`, select one existing annual record per year in the same local time zone. Supply the primary `calendar_id` and repeat the `additional_calendar_ids` query parameter for the other years. Check `missing_calendar_years` before using the total.
5. Create the iteration with `name`, `calendar_id`, optional `project_id`, `start_date`, `end_date`, and optional `manager_email`.
6. Use an iteration series only for genuinely repeated, back-to-back timeboxes. Check every generated date and project link.
7. For a cross-year iteration or series, include its selected `additional_calendar_ids` in the create command. To attach another year to an existing iteration, use `agent_update_iteration` or the authenticated planning PATCH with only `additional_calendar_ids` (the complete list) and the observed `expected_revisions`. This reserves the planning inputs. It is not on the [safe list](assignment-scheduling-and-delivery-control.md#changes-that-make-issued-work-stale), so do it while no affected work is issued. The server holds replacement rules used by issued work. Use the reported task and assignment IDs to coordinate that change.
8. Re-read the iteration, its `missing_calendar_years`, and the calendar checkpoint. Preview the schedule again and apply its fresh digest and task-version map. Follow any returned `assignment_refreshes` through ordinary PM model-aware reassignment. A profile owner's explicit annual choices take priority over iteration rules. Ask that owner or the operator to resolve a missing personal year or conflicting attendance.

Hold the schedule when any year is uncovered, the dates overlap an unintended timebox, or the project boundary is unclear. An older server needs an operator-supported upgrade before it can schedule an iteration spanning multiple calendars.

## Prepare the Team for the Plan

Do this after the iteration exists and before the first task enters it. A plan is staffed when every one of its tasks can name the capacity row that carries it.

### 1. Check the existing team

1. List the workers the plan needs. Take them from the plan itself: every agent, model or tier, role, and person it names for a task, and every reviewer. Note the tasks for which it names nobody.
2. Read the actor directory, each project's effective operating team, the iteration's capacity rows, and the runtime roster with each agent's profile binding and enabled state. The effective team comes from the project override or its initiative. A team membership grants neither project access nor runtime scopes. If the server requires a team, resolve a missing team before proceeding.
3. Resolve each planned worker to the existing person or agent ID, then match the worker's profile to a row of this iteration. Ask the owner to resolve duplicate names and ambiguous profile bindings. Record the result per worker:

| Result | Meaning | Next |
| --- | --- | --- |
| Ready | The worker is an authorized effective-team member with a profile and a row. An agent is also enabled and bound to that profile. | Use the row and keep the exact actor ID for routing. |
| No row | The eligible actor has a profile and the iteration has no row for it. | Add the row with that profile ID. |
| Missing identity or profile | The worker has no matching registered identity or usable profile binding. | Ask the operator for separate registration or binding and wait for a confirmed ID. |
| Outside the team or access boundary | The identity exists and lacks effective-team membership or project access. | Ask the authorized owner to resolve the gap. |
| Agent unavailable | The agent is disabled or its runtime is unavailable. | Ask the operator to resolve readiness. |
| Not named | The plan names nobody for one or more tasks. | Ask a person, as described below. |

A worker that is on the team but that the plan does not use needs no action. Do not remove rows.

### 2. Add capacity rows, or ask

A row added or changed
[stops issued work](assignment-scheduling-and-delivery-control.md#changes-that-make-issued-work-stale)
in every iteration where the person has a row.

- **The plan names the worker.** Add its missing capacity row with `team:write` and the existing profile ID, as described in [Create iteration capacity rows](#create-iteration-capacity-rows).
- **The plan needs an identity that does not exist or is not bound.** Ask the operator to register or bind it separately. Give the operator the required role and the tasks that wait for it. Re-read the directory and select the confirmed ID after registration.
- **The plan names nobody.** Ask a person who should take the tasks. Do not choose silently, do not put everything on one row, and do not leave the tasks unassigned for dispatch to sort out. Put one question to the project owner, or to the requester when the project has no owner:
  - the tasks without a worker, grouped by capability label, with their total effort;
  - for each group, the rows that could take it, with free capacity, the assignee recommendation, and its rationale;
  - your proposed worker per group.

  Assign nothing from these groups until the person answers. Record the answer with its date in a project update or the task timeline, and use it as the plan's assignment. When no person can be reached, stop at the `team` checkpoint and report who must answer.

### 3. Continue with planning

Continue only when all of these hold:

- every planned worker is Ready;
- every task of the plan has a named worker, from the plan or from a person's recorded answer;
- `plan-readiness` reports the `team` checkpoint `done`.

Report what you added and what you asked, for example: "Team: 4 of 6 planned workers existed; added 2 rows; asked the owner who takes the 7 documentation tasks."

## Configure Reusable Profiles

Review the reusable `TeamMemberProfile` linked to the existing actor. When authorized to maintain it, update:

- `display_name`, optional contact and headline;
- a concise summary of responsibilities and operating limits;
- notes that remain safe for routing context;
- `automation_enabled` according to the deployment's current recommendation policy.

Add profile skills with:

- a stable `skill_key` and human `skill_name`;
- a category;
- level and interest from `1` to `5`;
- `is_weakness=true` for material routing constraints;
- normalized keywords and explanatory notes.

Treat these values as recommendation evidence only. Never grant scopes, create an actor, assign an execution lease, or expose a secret because a profile matches a capability.

Prefer a few specific skills over a keyword dump. Record weaknesses that should lower routing confidence, such as missing domain knowledge, unsafe production access, or weak review independence.

## Create Iteration Capacity Rows

Add each participating profile to the iteration as a `TeamMember`. Treat this row as capacity ownership for that timebox.

Create these rows before you attach tasks to the iteration. A task's `assignee_id` can only point to a row of its own iteration, so an iteration without rows can hold work but cannot assign or schedule it. Read `plan-readiness` and confirm the `team` checkpoint is `done` before the first task create or import. When you cannot add rows, stop and name the person who must staff the iteration; do not fill it with unassignable work.

Set and review:

| Field | Meaning | Review rule |
| --- | --- | --- |
| `profile_id` | Reusable capability identity | Supply the existing profile ID. An iteration holds at most one capacity row per profile. |
| `agent_id` | Exact agent selected for the allocation | Include the existing agent ID with its `profile_id` so the server checks that actor's profile and membership. |
| `name`, `position`, `email` | Iteration display identity | Keep aligned with the profile where practical. |
| `availability_percent` | Portion of the timebox available to project work | Reduce for part-time or shared allocation. |
| `professionalism_coefficient` | Delivery-efficiency adjustment, constrained to `0.5..5.0` | Use documented team policy; do not inflate it to force a schedule. |
| `operational_utilization` | Portion reserved for operations and non-plan work | Set expected interrupt load before scheduling. |
| vacations | Date ranges unavailable during the iteration | Add all known absences before final scheduling. |

Use bulk team or vacation import only after previewing the source text or CSV and identifying the target iteration. Inspect skipped rows and errors; do not treat a partial import as complete.

Ensure every task `assignee_id` points to a team-member row from the same iteration. Do not assign a reusable profile ID or an actor ID to this field.

Before you add a profile to an iteration, read its capacity across the whole
window of the new iteration (`GET /api/team-member-profiles/{profile_id}/capacity`
with `start` and `end`, at most 366 days) and the rows it already holds in
overlapping iterations. A profile that is already allocated in an overlapping
iteration becomes over-allocated on the shared days. The baseline Auto-Schedule
(`POST /api/iterations/{iteration_id}/schedule`) is then refused with
`shared_capacity_overallocated` for every iteration that shares the profile, not
only the new one; the agent schedule apply still succeeds and lists the same
`capacity_issues` in its result. Lower `availability_percent` on one of the rows,
or move dates, before you add the row; when it is already refused, the refusal's
`capacity_issues` names the profile, the days and the iterations (see [When a
transition is refused](assignment-scheduling-and-delivery-control.md#when-a-transition-is-refused)).

A publish can also refuse with `committed_capacity_exceeded`. That code is about saved commitments, not rows: it means the commitments that this publish would save add overflow to a person's days, beyond that person's productive capacity on those days. Use the remedies in [When a transition is refused](assignment-scheduling-and-delivery-control.md#when-a-transition-is-refused), step 4.

### Rows for agents

An agent carries planned work the same way a person does: through the capacity row of its profile.

- Read the agent roster and note each agent's profile binding. An operator sets the binding; ask for it when an agent you will dispatch has none.
- Create one row per eligible profile. Supply its existing `profile_id` and
  the exact `agent_id` on create or update when the allocation names an agent.
  The row still carries shared capacity for the profile. Resolve missing or
  ambiguous identities before adding rows.
- Expect one sequence per row. The scheduler places a row's tasks one after another and different rows side by side, which matches one current task per agent. Agents that share a profile share a row and a sequence.
- Add reviewer profiles as rows too, so verification routing finds them and review load is visible.
- New rows reserve 20 percent for operations. Keep `operational_utilization` at the agent's real share of other duties.

The steps and the server rules behind them are in [plan-mapping-and-roadmap.md](plan-mapping-and-roadmap.md#staff-the-iteration-with-the-agents-that-do-the-work).

## Read the Live Routing Inventory

When the server advertises `model-aware-routing-v1`, read its provider-neutral
model catalog and enriched exact actor roster before assessment or dispatch.
For each candidate, keep these layers separate:

| Layer | Evidence to read | What it cannot prove |
| --- | --- | --- |
| Reusable profile | Kind, automation flag, assignment modes, precise skills, levels, weaknesses | Actor identity, permission, live runtime, or capacity |
| Iteration capacity owner | Workload, availability, vacations, schedule | Authenticated dispatch identity or model capability |
| Exact actor | Enabled state, role, scopes, profile binding, queue revision, last seen, current work | Model adequacy by itself |
| Active model binding | Stable catalog key, binding/catalog revisions, reasoning/context tiers, modality/tool/data-policy labels, cost/latency tiers, verification freshness | Credentials, provider access, or cryptographic runtime attestation |

Use only active bindings and live catalog metadata. Treat the configured alias
as intended runtime and the worker's later observed model as self-reported
evidence. Do not derive a tier from a provider-facing model name, profile prose,
or price. A capability match never bypasses actor scopes, purpose compatibility,
queue policy, schedule, workload, or vacation gates.

A normal PM may read this secret-free inventory but must not create, edit,
enable, disable, or rebind model metadata. Ask an operator to correct missing or
stale catalog/binding data. If the feature, catalog, roster, or required
metadata is absent, stop automated model-aware selection and record a supervised
compatibility-routing handoff; never fill the gap from memory or inference.

## Review Capacity and Workload

For every prospective capacity owner:

1. Read member vacations.
2. Read member capacity and inspect `working_days`, `vacation_days`, `available_days`, `effective_days`, `adjusted_days`, and `hours`.
3. Read workload and inspect `capacity_days`, `allocated_days`, `free_days`, `workload_percent`, and `workload_status`.
4. Investigate yellow or red workload before assigning more work.
5. Compare task effort, constraints, dependencies, and iteration dates with the free capacity.
6. Re-run scheduling and re-read workload after assignment or effort changes.

A capacity row read (`GET /api/team-members/{id}` or `GET /api/iterations/{id}/team`, MCP `workspace_list_iteration_team`) and the result of `agent_create_team_member` and `agent_update_team_member` list the row's active dated adjustments in `active_adjustments`; withdrawn adjustments are not listed. Each one replaces `availability_percent` on its dates only, so read it before you compare a row's base percentage with its hours. After an iteration closes, its closure (the close response, or `closure` in planning readiness) lists `released_hours_by_row`. Those rows are recomputed on every read from the current rows. When a row changed after the close, they can differ from `released_hours`, which is the value recorded at the close.

Until the live capabilities contract states that aggregate iteration capacity and member vacation calculations are reconciled, use per-member capacity and workload detail for assignment decisions. Record any difference from the iteration summary rather than choosing the more convenient number.

Do not hide overload by lowering effort, increasing professionalism, or removing vacations. Adjust scope, dates, allocation, assignee, or deferral explicitly, and check each edit against the [safe list](assignment-scheduling-and-delivery-control.md#changes-that-make-issued-work-stale) while work is issued.

Capacity, workload and calculated dates are not a forecast of how long delivery
takes. For that, [forecast elapsed time](assignment-scheduling-and-delivery-control.md#forecast-elapsed-time).

## Change Capacity Over Dates

None of the commands below is on the
[safe list](assignment-scheduling-and-delivery-control.md#changes-that-make-issued-work-stale):
make each change before you dispatch, or once the affected runs have submitted
and their reviews are recorded.

Use dated changes instead of editing a row's base percentage when the change covers only some dates. Every command has the same shape: preview first, read the effective capacity and the refusal or shortfall, then apply the same payload, sending the preview's `observed_revisions` map as `expected_revisions`. The adjustment and transfer previews return `observed_revisions`; only the iteration date-move preview returns `expected_revisions`. Use the MCP tools below; the matching application REST routes are a separate human/session surface.

| Need | Preview, then apply | Use it for |
| --- | --- | --- |
| A row works a different share on some dates | `agent_preview_capacity_adjustment` (`/api/team-members/{member_id}/capacity-adjustments/preview`), then `agent_apply_capacity_adjustment` (`/api/team-members/{member_id}/capacity-adjustments`) | One dated replacement of a row's availability percentage, up to 366 days. Withdraw earlier adjustments in the same command with `withdraw_adjustment_ids`. |
| A person lends part of a row's capacity to another row until a return date | `agent_preview_capacity_transfer` (`/api/team-capacity-transfers/preview`), then `agent_apply_capacity_transfer` (`/api/team-capacity-transfers`) | A temporary transfer between rows of one person or agent profile. Shares return on their own after `end_date`. |
| Return a transfer early | `agent_preview_capacity_transfer_withdrawal`, then `agent_withdraw_capacity_transfer` (`/api/team-capacity-transfers/{group_token}/withdraw`) | Give back every row of one transfer together. Dates already elapsed keep their lent capacity. |
| Move an iteration's start, end, or calendar | `agent_preview_iteration_date_move` (`/api/iterations/{id}/date-move/preview`), then `agent_update_iteration` with the same fields and the returned `expected_revisions` | Check each person's shortfall on each date before the period changes. A changed iteration is refused. |

Before you apply, read the preview's `effective_capacity` or `shortfalls` and confirm the changed dates. Refusals name the rule, for example `capacity_adjustment_overlap` (an existing adjustment covers some of the dates; withdraw it in the same command to replace it), `capacity_adjustment_outside_iteration`, `capacity_adjustment_unscheduled` (add the row to an iteration first), `capacity_transfer_in_past` (a transfer starts today or later), `capacity_transfer_out_of_range` (a source would go below zero or the target above 100 percent), `capacity_transfer_profile_mismatch`, `capacity_transfer_ended`, and `date_move_range_invalid`. Correct the input and preview again; never retry the same payload unchanged. A changed iteration refuses the command with `iteration_version_conflict`; a changed planning scope refuses it with `planning_scope_changed`. Re-read the preview before you apply again.

## Complete Phase Contracts

### Phase 2: Define the outcome hierarchy

**Preconditions**

- Confirm authority and the intended outcome.
- Resolve whether the work belongs to an existing project or new project.

**Required reads**

- Read initiatives, projects, summaries, milestones, releases, calendars, and iterations.
- Read current project updates and target-date risk before changing health or dates.

**Allowed mutations**

- Create or update initiative, project, milestone, release, calendar, and iteration records within granted authority.
- Preserve accepted source and ownership links.

**Exit and postcondition checks**

- Re-read the full hierarchy and confirm one accountable project plus one real execution iteration, or record an explicit Triage disposition.
- Confirm dates and ownership do not conflict.
- Confirm the project has `start_date`, `target_date`, and `owner_profile_id`,
  and that every milestone the plan names exists as a record. Report a project
  that would have no bar on Projects, Roadmap view as unfinished planning.

**Evidence and stop rules**

- Record chosen IDs, date rationale, owner, health rationale, and source.
- Stop on ambiguous ownership, unsupported project mutations, invalid dates, or a required operator approval.

### Phase 3: Set up the team and dispatch roster

**Preconditions**

- Confirm the iteration and calendar.
- Obtain approved staffing and expected operational load.

**Required reads**

- Read profiles and skills, iteration team, vacations, capacity, workload, and—when supported—the enabled actor roster with profile bindings, active model bindings, catalog revisions, and last-seen evidence.

**Allowed mutations**

- Update existing profiles and profile skills when authorized.
- Add or update iteration team rows and vacations.
- Request actor provisioning or profile binding from an operator; do not perform secret administration.

**Exit and postcondition checks**

- Re-read each capacity row, vacation list, capacity, and workload.
- Read `plan-readiness` and confirm the `team` checkpoint is `done` with a
  nonzero `team_member_count` before any task enters the iteration.
- Confirm every agent you intend to dispatch is bound to a profile that has a
  row in this iteration, and every row links a profile.
- Confirm every worker the plan names is Ready, and every task for which the
  plan names nobody has a person's recorded answer.
- Confirm every intended automated target is already provisioned, enabled,
  purpose-compatible, separately authorized, and backed by current live metadata
  before later dispatch. Do not call this task-specific eligibility until a
  current assessment and routing preview apply the remaining hard gates.

**Evidence and stop rules**

- Record capacity assumptions, overload decisions, profile-skill rationale,
  actor/binding revisions, metadata freshness, availability evidence, and
  unresolved staffing risks.
- Stop when capacity is negative without an accepted mitigation, vacations are
  incomplete, required live routing metadata is unavailable, or a
  profile/model match is being mistaken for permission or dispatch eligibility.
