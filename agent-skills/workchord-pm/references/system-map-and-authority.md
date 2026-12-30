# System Map and Authority

Use this reference to choose the correct WorkChord object, establish authority, and keep planning, assignment, execution, and verification separate.

## Contents

- [Map decisions to objects](#map-decisions-to-objects)
- [Keep execution dimensions separate](#keep-execution-dimensions-separate)
- [Establish authority and scope](#establish-authority-and-scope)
- [Select an operating mode](#select-an-operating-mode)
- [Enforce role ownership](#enforce-role-ownership)
- [Admin access and admin reads](#admin-access-and-admin-reads)
- [Agent keys, roles and scopes](#agent-keys-roles-and-scopes)
- [Switch to managed sign-in](#switch-to-managed-sign-in)
- [Stop and escalate](#stop-and-escalate)

## Map Decisions to Objects

| Object | Put here | Keep out |
| --- | --- | --- |
| Initiative | A strategic grouping shared by several projects | Executable steps or worker queue order |
| Project | One accountable outcome, owner, health state, dates, updates, milestones, and releases | A single implementation action |
| Milestone | An intermediate outcome or checkpoint inside one project | Iteration capacity or claim lifetime |
| Release | A project-scoped shipping or rollout record | General planning timeboxes |
| Iteration | A dated execution and capacity boundary linked to a calendar and optionally a project | Unaccepted or unclear intake |
| Triage item | An uncertain request, source, duplicate candidate, classification, and disposition | Work a worker may immediately execute |
| Task tree | Accepted scope, decomposition, dependencies, ownership, and schedule | Strategy or unrecorded discoveries |
| Team member profile | Reusable capability, interest, and weakness evidence | Permission, credentials, or leases |
| Iteration team member | Capacity ownership, availability, utilization, workload, and vacations for one iteration | Exact authenticated process identity |
| Agent actor | An authenticated automation identity and enforced scopes | Capacity accounting or proof of task acceptance |
| Agent-team topology | Operator-reconciled logical membership, package handoff, and runtime readiness | Task-specific capacity or current availability |
| Agent task assignment | Exact actor dispatch, purpose, rank, and not-before time when the server supports it | Capacity or exclusive execution |
| Claim | Temporary exclusive execution lease | Durable dispatch or task lifecycle |
| Agent run | One traceable execution attempt and its evidence | Acceptance or closure |

Keep uncertainty in Triage. Promote it to executable work only after selecting a real iteration and creating an executable task payload. Keep parent tasks as roll-up structure; dispatch only leaf tasks.

## Keep Execution Dimensions Separate

Track all five dimensions independently:

1. Set capacity ownership through the iteration `TeamMember` referenced by `Task.assignee_id`.
2. Set exact process dispatch through a durable actor assignment only when the live server supports it.
3. Track the business lifecycle through `planned`, `active`, `resolved`, and `closed`.
4. Track temporary execution exclusivity through the claim and its expiry or fence.
5. Track each attempt through an agent run, progress events, terminal result, and artifacts.

Never infer one dimension from another. In particular, do not interpret a matching profile, `agent` label, ready result, capacity assignee, active task, or running trace as an exact actor assignment.

### Separate the actor, runtime, model and publisher

Four facts describe who did a piece of work. Record each one for itself:

| Fact | What it is | Where to read it |
| --- | --- | --- |
| WorkChord actor | The authenticated identity with its role, scopes and profile | The actor roster, the assignment and the run |
| Runtime | The client that runs the agent's session, also called the harness | The session the actor declared on its run or review, or its report |
| Bound model | The model an operator's binding lets this actor run, with its effort | The binding's ID and revision and its `configured_model_alias` |
| Model publisher | Who publishes the model, whatever service or client serves it | The model catalog's `publisher_key` |

One runtime can offer several models, one actor can hold several bindings, and
one model can be reached through different clients. So no fact stands in for
another:

- **Route by actor and binding, not by client.** The same steps apply when the
  roles run in different clients and when a client is new. An operator first
  registers the new client's actor, profile and binding. `harness` in
  `brief.routing` is a label for people, not a check.
- **Resolve required capabilities for each role.** Check the PM, the worker and
  the reviewer each against its own actor and binding: scopes and skills come
  from the actor and its profile, tools and data policy from the binding, and
  reasoning and context tiers from the catalog entry. A client that can edit
  and build for the worker proves nothing about the reviewer's client. The
  server checks execution and verification candidates against the task's one
  current assessment, so write what only the reviewer needs in
  `reviewer.instructions`.
- **Prove review independence from the work.** The reviewer is another actor
  with another profile and contributed nothing to the task. Where the project
  requires a different review publisher, its publisher is known and differs
  from every contributor's. A shared client does not disprove independence,
  and another client, a renamed model or a new alias does not prove it.
- **Treat a swapped client as a new check, not a transfer.** When one role
  moves to another client, read the roster, bindings, project access and
  [reviewer feasibility](assignment-scheduling-and-delivery-control.md#check-reviewer-feasibility)
  again. Finished work keeps the attribution it was recorded with. Moving open
  work to another actor needs an explicit reassignment with its reason, and
  the owner's approval where the owner or the project restricts who may do it.

For several tasks delivered together, follow [Route models across a
batch](verification-rework-and-recovery.md#route-models-across-a-batch).

## Establish Authority and Scope

Treat this as PM phase 1.

### Preconditions

- Obtain a configured WorkChord connection and an already provisioned PM actor or authorized human session.
- Obtain the intended workspace, initiative, project, or iteration from the request or existing records.
- Keep all credentials in the runtime secret store; never echo or persist them.

### Required reads

1. Read live capabilities if available; otherwise enumerate the connected tools and record supervised-v0 mode.
2. Read actor identity, enabled state, role, profile binding, scopes, work policy, and concurrency limit when exposed.
3. When the server advertises `agent-team-master-v1`, read
   `agent_get_team_setup_status` or `GET /api/agent/team-setup/status` and
   confirm this PM is configured and ready in the bound topology. When the
   server advertises `agent-team-master-v2`, read `agent_get_team_topology`
   or `GET /api/agent/team-setup/topology`. Use the PM marked `primary_pm`
   for team-wide work and projects without a delegate. For the selected
   project, confirm the responsible PM in `pm_project_owners` and check its
   project grants independently. On `pm_project_owner_required`, pass the
   decision to that PM.
4. Read projects, iterations, governed labels, reusable templates, and Tasks, Pipeline view.
5. Read the selected project summary, iteration summary, relevant task tree, Triage queue, and current updates.
6. Check server/API compatibility against the installed skill manifest when one is present.

### Allowed mutations

- Select an existing planning boundary without mutation.
- Create or update planning objects only after confirming the exact required surface and scope.
- Ask an operator to provision or bind an actor when identity administration is required.
- Read the bound secret-free agent-team status; do not call operator-only setup
  validation, planning, apply, adoption, replacement, or activation surfaces.

Do not create actors, reveal keys, rotate secrets, edit runtime configuration, or broaden scopes as a normal PM action.

For `pm_harness_session_required`, `pm_harness_writer_changed`, or
`pm_harness_session_expired`, leave the mutation pending and report the
refusal to the operator. Resume once the harness is running with a current
writing session. Reload the selected work and the last receipt. Use the same
idempotency key and command payload to recover an ambiguous response.

Treat an externally relied-on target date, release boundary, scope promise, or
reported health commitment as a stakeholder commitment. Before changing one,
identify the accountable business owner named on the project or decision record
and obtain that owner's explicit approval. Represent approval durably in the
task timeline or project update with approver identity, decision, date,
correlation/source link, and affected object IDs; a chat acknowledgement without
an attributable record is not sufficient. If no accountable owner or approved
recording surface exists, leave the commitment unchanged and report a proposal.

### Exit and postcondition checks

- Name the selected project and iteration, or state that the request remains in Triage.
- Name every mutation class the actor can perform and every required action that remains human/operator-only.
- Re-read the chosen objects before entering the next phase.

### Evidence to record

- Record server/API contract, operating mode, actor ID, relevant scopes, planning boundary IDs, missing features, and escalation owner.
- Record no credential value.

## Select an Operating Mode

### Assigned-work v1

Select assigned-work v1 only after the server explicitly advertises all features used by the flow, including actor/profile identity, durable actor assignments, authoritative current/next work, snapshot-bound pagination, work ETags, complete context, atomic and fenced begin/submit, independent review, and typed recovery.

Use the server's actor roster and assignment state as authority. Never recreate queue selection locally.

### Supervised v0

"Supervised v0" names a server mode, chosen from the features the server
advertises. It is not the same as a run that a coordinator supervises: a
coordinator or a person may keep the WorkChord state, the pull request and the
merge in either mode, and a workspace in assigned-work v1 may still run that way.
Say "supervised v0" only for the server mode, and "coordinator run" for the
other.

Select supervised v0 when any required feature is absent. Apply all of these constraints:

- Dispatch one explicit task ID to one unique actor.
- Allow one current task per actor.
- Keep a human or accountable PM in the claim/run/status reconciliation loop.
- Use existing pipeline, task, timeline, run, and claim reads; do not pretend they form an atomic state.
- Keep final verification and stale-work recovery human-controlled.
- Record any partial failure between separate mutations and re-read before continuing.

Do not call a global ready-list result an actor assignment. Do not direct unattended parallel workers from supervised v0.

### Run as a coordinator

In a coordinator run, the coordinator keeps the WorkChord state for workers and
reviewers that it starts as subagents. When those subagents hold no agent keys,
the server records nothing about them by itself, so the coordinator records the
facts below for every task. It records status changes and reviews with the
operator's credential: the workspace admin key, or an operator's signed-in
session, used in the coordinator's own process. A PM agent holds neither and
hands these writes to the operator.

Record these five facts for each task:

| Fact | What to write | Where |
| --- | --- | --- |
| Implementer model | The model and harness that actually did this task, as the worker reported them, and every other contributor to its commits. When the model is not the task's first choice, also the planned choice, the reason and who decided. | The `reason` of the review call (below), and the run journal. |
| Reviewer model | The model and harness of the independent reviewer, as it reported it. | The `reason` of the review call, and the run journal. |
| Commit range | The base and head commits of the reviewed work, and the pull request when there is one. | The `evidence` of the review call; the pull request or commit as a task link with `workspace_create_task_github_link` (`POST /api/tasks/{task_id}/external-links/github`), added [only while no work on the task is queued or running](verification-rework-and-recovery.md#link-the-pull-request-when-it-opens); and the run journal. |
| Verdict | The reviewer's verdict per acceptance criterion and its reason. | The review call `POST /api/tasks/{task_id}/review` with `verdict`, `reason` and `evidence`, and the run journal. |
| Decisions | Each decision taken for the task: scope or plan changes, waivers, owner approvals, a [comparison of later commits](verification-rework-and-recovery.md#decide-what-later-commits-need), the [decision after repeated rejections](verification-rework-and-recovery.md#decide-before-another-round), follow-ups filed. | An owner's approval: `POST /api/tasks/{task_id}/approvals` (MCP `agent_record_owner_approval`), as in [Record an owner's approval](intake-planning-and-task-briefs.md#record-an-owners-approval). Other decisions: the decisions of a project update, `POST /api/agent/projects/{project_id}/updates` (MCP `agent_create_project_update`) with the PM agent's own key, or Projects → select a project → Post update for a person. Both: the run journal. |

Follow these rules when you record them:

- **Write the reviewer's verdict and both models into the review reason.** The
  review call carries no model field. Made with the admin key, it needs
  `X-Review-Override: true` and `X-Command-Reason`; a signed-in operator or
  owner who did not contribute to the work reviews without the override.
  Write in `reason` the
  reviewer's verdict, the reviewer's model and the implementer's model, so the
  task history shows who reviewed what.
- **Record what ran, not what was planned.** Take each model from the worker's
  or reviewer's own report and compare it with the model you started that
  subagent on. Settle a difference before the review. Write "not observed" when
  neither shows it, and never fill the gap from `brief.routing`. These are
  reports, not attestation. The [worked
  example](verification-rework-and-recovery.md#worked-example-mixed-first-choices)
  shows one record per task.
- **Do not count an override as an independent verdict.** Release acceptance
  does not count a review recorded with an operator override as an independent
  verdict. Report such tasks in the project update as accepted by an operator
  override on an independent reviewer's verdict, and do not describe them as
  independently accepted.
- **Record the owner's approval on a start-gate task.** When a task's brief
  sets `owner_approval_gate`, the accepting review alone does not release the
  tasks that wait for it: they are refused a start with
  `owner_approval_required` until the owner's approval is recorded on the gate
  task with `POST /api/tasks/{task_id}/approvals`. Record the approval besides
  the accepting review when you close it.
- **Know what the admin key cannot do.** It cannot post task comments or task
  events, so a coordinator run that writes with it leaves no progress events on
  the task. Put progress and evidence in the review reason and evidence, the project
  update and the run journal instead. Agent keys cannot post task comments
  either.
- **Keep a durable run journal.** Keep one journal per run outside the
  repository and outside any scratch or temporary directory that a reboot or
  cleanup removes: the `workchord-iteration` journal file, or a file the
  operator names. Write each fact when it happens, not at the end of the run,
  so a restarted coordinator can continue from it.

## Enforce Role Ownership

| Decision or transition | Owner |
| --- | --- |
| Scope, priority, dependencies, labels, capacity assignee, schedule, queue, reviewer | PM or planner |
| Actor/key provisioning and scope grants | Operator or administrator |
| Claim, run, progress, `planned -> active`, `active -> resolved` | Assigned worker |
| Acceptance verdict, `resolved -> closed` (after the delivery merge is verified), or rejection `resolved -> active` | Independent reviewer (`verifier` role) or an accountable person; never a PM agent |
| Recovery of abandoned or inconsistent execution | PM/recovery owner, using an audited server action when available |
| Automatic parent roll-up | Server |

Avoid changing worker-owned active state merely to improve board appearance. Record a blocker or recovery decision instead.

Distinguish product security work from platform identity administration. Actor
scopes, credentials, keys, runtime secrets, and identity bindings remain
operator/admin-owned. A task that changes the product's authorization behavior
may be planned only with an accountable security owner, explicit permitted test
environment and rollback expectations, threat/risk evidence in the brief, and a
human or separately scoped independent verifier. Never put credentials in the
brief or let a capability profile substitute for security approval.
Record the security owner's approval before dispatch as an owner approval record
(see [Record an owner's approval](intake-planning-and-task-briefs.md#record-an-owners-approval)),
or in an attributable task event or project update with owner identity, decision, date, affected boundary,
test/rollback conditions, source/correlation link, and reviewer identity. If the
organization's authoritative security owner cannot be identified or the
approval cannot be recorded durably, keep the task out of executable queues.

## Admin Access and Admin Reads

The workspace admin key is for scripts, the CLI and break-glass recovery run by
a person. Never request, receive, store, paste, or send it, and never ask a
person to type it into a page for you.

- **Read admin facts with your own key.** An owner or workspace admin can grant
  your actor the `admin:read` scope (`PATCH /api/agent/actors/{actor_id}` with the
  full scope list). With it, your agent key can GET the admin reads that Team,
  Models, Access and Settings use: team-setup status, report and starting points,
  actors, model catalog and bindings, routing keys and calibration contracts,
  settings, maintenance windows, principals, hierarchy audit and migration
  diagnostics. Over MCP use `system_get_admin_settings`,
  `system_get_admin_team_setup_status` and `system_get_admin_model_catalog`; the
  `admin_read` entry of the agent-connect document lists the scope and tools.
  Responses leave out keys, tokens, passwords and credential-delivery references,
  and every read is audited under your identity. The scope never permits a write;
  it is not part of any scope preset and is not team-setup drift.
- **Leave admin changes to people.** A signed-in owner or operator administers
  with their own session (`GET /api/auth/me` reports `admin`); in a
  trusted-local workspace a person confirms with a one-time code from
  `python -m app.cli.local_admin_code` on the server. Sensitive changes ask for a
  fresh confirmation: a `step_up_required` refusal means a person must sign in
  again or enter a new code in the browser. Report it; do not retry. Only an owner,
  or the key, grants or revokes `owner` and `operator`, and the last owner cannot
  be removed except with the key (`last_owner_required`). The AI authoring
  helpers need project edit, not the key.
- **Report key use you did not expect.** `GET /api/auth/admin-key-usage` shows the
  key's last use; a `browser` last use means someone pasted it into a page, and
  the owner should rotate it if that was not expected. On a managed server with no
  admin, a person signs in and claims it with `POST /api/auth/admin-claim`, the
  key in the body.
- **Runtime identity changes are settled by an operator.** When a member's
  `runtime_identity.state` is `changed`, the operator confirms that the new
  instance is theirs and settles it with
  `POST /api/agent/team-setup/members/{actor_key}/runtime-identity/acknowledge-change`,
  sending `previous_instance_id` and `acknowledged_instance_id` exactly as the
  status shows them (`null` for a runtime that sent no identity). Nothing the
  runtime sends settles it. It is a sensitive admin write: an admin browser
  session needs a fresh step-up first (a new sign-in, or a local admin code in a
  trusted-local workspace); the admin key and agent keys are not asked. While a refused instance is on record, requests with
  the member's key do not refresh `last_seen_at`; the accepted runtime acknowledges
  again to clear the refusal.
- **Unconfirmed key delivery blocks only that member.** A team setup plan is
  blocked by a member whose key delivery is unconfirmed only when the plan changes
  that member or reuses its credential or runtime reference. Otherwise the plan
  carries a `warnings` entry naming the member and proceeds. The operator recovers
  the member separately: a new `credential_ref` in Advanced, then approve and
  confirm its `replace_member` action.

## Agent Keys, Roles and Scopes

Read these rules before you change an actor, a profile or a project role.

- **A trusted-local agent key is not the local person.** It reads every project
  and writes as its scopes allow. Without the `admin` scope it cannot change a
  person's availability calendar or absences (`profile_owner_required`); with
  `admin` it acts as a workspace operator there, and for the full quota view.
  No agent key, whatever its scopes, records an owner's decision, acts under the
  local browser's chosen profile or binds a profile seed key: the server refuses
  agents for those. The PM agent never records the workspace owner's
  `owner_decision` (a postponement) itself. It may record an owner approval
  record where the [API and MCP reference](api-and-mcp.md) allows it. Owner
  decisions are the workspace owner's only. Seed-key binding is the operator's
  or the local person's; name it for them.
  On a managed server `admin` is not enough; see [Switch to managed
  sign-in](#switch-to-managed-sign-in).
- **Never grant a project role to your own principal.** The server refuses it
  with `project_role_self_change`, and a grant beyond your own project role with
  `project_role_above_own`. A role change is the owner's. You grant project roles to other agents' principals only while you
  prepare the owner's switch to managed sign-in, with the mapping in [Before the
  switch](#before-the-switch). Any other role change is the owner's; name it for
  the owner instead of making it.
- **A PM agent is never routed execution, rework or recovery work, and may not
  hold `work:execute`.** Creating or changing a PM actor so that it would hold
  the scope is refused with `pm_work_execute_refused`. Give execution work to a
  worker agent. When the actor roster shows `pm_holds_work_execute` on a PM, the
  operator removes the scope: by confirming that member's `revoke_extra_scopes`
  action in team setup, or by updating the actor's scopes without it. A team
  setup never offers it for keeping.
- **An agent actor is never linked to a person's profile.** Creating an actor on
  one, moving an actor to one, or a team setup member whose `profile_key` names
  one is refused with `agent_profile_is_person`; use an agent or hybrid profile.
  A profile with a linked agent cannot be changed to person kind
  (`profile_kind_person_agent_linked`); first link the agent to another agent or
  hybrid profile. A link made before this rule is kept. The actor roster reports
  it in `warnings` and a team setup plan names it in `warnings`; routing gives
  that actor no work until it is relinked.
- **A re-applied team setup plan can keep scopes beyond a member's preset.** Read
  scopes, and privileged scopes an operator already confirmed keeping, are in a
  `keep_extra_scopes` note, and every apply keeps them. Privileged scopes that
  nobody confirmed (`admin`, and every write or execute scope) are in a
  `privileged_extra_scopes` note. They make the member's action an update that
  drops them, even for an unchanged manifest entry, and its status shows
  `actor_scope_mismatch`. The operator keeps them only when the owner granted them
  on purpose, by confirming and applying that member's `keep_extra_scopes` action
  (alone or with the update); the confirmation is remembered. Extras are removed
  only by the confirmed `revoke_extra_scopes` action, which also forgets the
  confirmation. Keep and revoke for one member are never approved together.
  Report the notes to the operator; the plan surfaces are operator-only.
- **On a managed server an agent key needs the operator workspace role** to plan
  or apply a team setup, or to settle a member's runtime identity change. Without it the
  server refuses with `workspace_role_required` and names the `principal_id`.
  Ask the workspace owner to give that principal the role, then repeat the
  command.
- **Per-model duplicate profiles of one agent are merged by a workspace
  operator,** not by you. On the Team page, in the surviving profile's drawer, the
  operator opens "Merge a duplicate into this profile". The routes are
  `GET /api/team-member-profiles/{id}/merge-preview?source_profile_id=...` and
  then `POST /api/team-member-profiles/{id}/merge` with `source_profile_id`,
  `preview_digest`, `expected_revisions` and a `reason`. Blocking conflicts come first: two rows of
  the profiles in one iteration, different kinds, a sign-in on the duplicate, and
  different default calendars. The duplicate stays as a tombstone
  (`merged_into_profile_id`) and refuses new rows and links with
  `profile_merged`. When both profiles had seed keys, the server only warns
  (`seed_key_kept_on_merged_profile`): someone must change the team manifest
  members that used the duplicate's key to the survivor's key before the next
  team setup apply. Name duplicates for the operator.

## Switch to Managed Sign-In

The owner switches a workspace from trusted-local to managed sign-in. You never
drive the switch. You prepare the team before it and check the team after it.

On a managed server an agent key reads only the projects its principal holds a
project role in. The key keeps working, but without a role it sees empty lists
and gets `403` or `404` on project records. The `admin` scope no longer makes an agent an
operator either. Grant the roles while the workspace is still trusted-local, so
no agent loses its work at the switch.

### Before the switch

1. **List the agents.** Read the agent roster for every actor the team needs.
   With `admin:read`, read `GET /api/auth/principals` and match each agent
   principal's `agent_actor_id` to the roster `id`; the principal's `id` is its
   `principal_id`. Without that scope, ask each agent's runtime to read
   `GET /api/auth/me` with its own key: `principal.id` is its `principal_id`
   and `projects` maps each project id to its current project role. A key that
   was never used may have no principal yet; its first request creates one.
2. **Map each agent to a project role** in every project it works in. Its
   scopes still apply; the role only opens the project.

   | Agent role | Project role | Opens |
   | --- | --- | --- |
   | `pm` | `manager` | Reads, task create and edit, iterations, schedule, releases, postponement, replacement, and project role grants |
   | `worker` | `executor` | Reads, then begin, renew and submit of its assigned work |
   | `verifier` | `reviewer` | Reads and review verdicts |

   `viewer` only reads. `editor` creates, edits and executes, but neither
   reviews nor manages.
3. **Grant the roles after the owner approves the list.** Send
   `PUT /api/auth/project-members/{project_id}/{principal_id}` with
   `{"role": "<project role>", "reason": "<why>"}`; the reason needs at least
   eight characters. `planning:write` alone is not enough: first the owner or
   an operator grants your own principal the `manager` role on each project.
   Only then does your key grant the other agents' roles there. An agent key
   with the `manager` role grants, changes and revokes any role of another
   principal; an agent with another project role may grant only that role.
   An agent key cannot change its own project role (`403
   project_role_self_change`), and a change beyond its own role is refused with
   `403 project_role_above_own`. Each grant is audited. People
   have no accounts until they sign in after the switch, so their roles wait
   for the owner.
4. **Confirm the grants.** Each agent's `GET /api/auth/me` now lists the
   project and role in `projects`. On a trusted-local workspace the roster shows
   `project_access: true` for every agent, so it proves nothing yet.
5. **List what only the owner can give.** An agent that plans or applies team
   setup, or settles runtime identity changes, needs the `operator` workspace role on a
   managed server. With the `admin` scope alone it is refused with
   `workspace_role_required`. Only an owner or the admin key grants that role,
   with `PUT /api/auth/workspace-members/{principal_id}`. Name these agents for
   the owner to decide; never request the role yourself.
6. **Hand the owner the plan:** the approved grants, your own principal with the
   role you need, the agents above, the observers to pair again and the people
   to link after the switch.

### After the switch

1. **Check one key per role.** Read `GET /api/auth/me` with your own key:
   `mode` is `managed`, `projects` lists your roles, and `access_notice` is
   `null`. Ask one worker runtime and one reviewer runtime to do the same with
   their keys, and to connect over MCP at `/api/mcp` with
   `Authorization: Bearer <key>`. The MCP `initialize` must succeed, and
   `agent_get_capabilities` must return `access_notice` as `null`.
2. **Read the roster.** `project_access: false` marks an agent that reads no
   project. Team shows a banner with their count. Ask the owner to give such
   an agent its role, and do not dispatch to it before then.
3. **Act on the codes.**
   - `access_notice` with code `no_project_membership`: the key's principal holds
     no project role. REST responses also carry the header
     `X-WorkChord-Notice: no_project_membership`. The notice appears on
     `GET /api/auth/me`, the capability response, team setup status
     (`GET /api/agent/team-setup/status`, MCP `agent_get_team_setup_status`) and
     on `403` and `404` refusals. It names the `principal_id` and the next step,
     `PUT /api/auth/project-members/{project_id}/{principal_id}`. A workspace
     owner or operator, or the project's manager, grants the role with a reason;
     the server never grants one itself. After the switch you do not grant it
     yourself: report the `principal_id` to the owner. Do not retry the empty
     read or report the work as missing.
   - `identity_migration_required` (`503`): the database has no workspace
     operator yet. The deployment operator runs the repair step after the
     migration step; the refusal names it. You do not run it: report the
     refusal to the owner, then repeat the request once the repair is done.
   - `workspace_role_required`: an agent with the `admin` scope but without the
     `operator` workspace role tried to plan or apply team setup, or to settle a runtime
     identity change. The refusal names the `principal_id`. Report it to the
     owner, who decides on `PUT /api/auth/workspace-members/{principal_id}`.
4. **Leave people to the owner.** Observers paired from a local browser stop
   with `authentication_required`; a signed-in person pairs them again. Each
   person signs in once. The owner then grants their project roles and links
   each account to the person's existing work profile with
   `PUT /api/auth/principals/{principal_id}/profile`, which keeps their My Work
   queue and history. Local admin codes no longer apply; admins confirm
   sensitive changes by signing in again (`step_up_required`).
5. **Record the result** in a project update: the keys checked, the codes seen,
   the roles granted, and what still waits for the owner.

## Stop and Escalate

Stop before mutation when any of these conditions holds:

- The actor, planning boundary, or required permission is unknown.
- The request needs actor creation, key handling, or a broader scope.
- Two projects or iterations could own the same task and the requester has not chosen.
- The server does not expose a required durable assignment, verification, or recovery operation.
- The task, assignment, claim, run, and status disagree about the current owner.
- A `401`, `403`, compatibility failure, or ambiguous terminal write occurs.

Report the conflicting IDs and states, the last confirmed version, the missing operation, and the lowest-risk next owner. Do not improvise around the authority boundary.
