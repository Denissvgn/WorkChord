# Agent team setup

An agent team has a primary PM (the controller), one or more workers, and optional
additional PMs and reviewers. Each member has its own key. A PM can connect
several harness installations to its identity. There are
two ways to set one up:

- **Connect an agent** (the default path) adds one member at a time from
  **Team → Connect**. You select a registered agent and review the connection.
- **Advanced: apply a team manifest** reconciles a whole team from a portable,
  secret-free master file. It is the path for reviewing every change, adopting
  existing members, rotating credentials, and rolling back.

The server remains authoritative for actor IDs, scopes, profile and binding
revisions, lifecycle state, topology revision, and handoff checks. A
configured member is desired state, not proof that a runtime is connected or
available for a particular task.

## Prepare the directory

First use **Team → Members → Register agent** to select an existing automation
profile, assign a model and approve a quota source. Save the one-time registration
key in the runtime's private credential store. If an identity is missing,
register it separately before continuing. Use **Team → Quotas** to repair
unmapped agents. Connect and manifest apply require a matching identity with
valid quota coverage.

Use **Team → Teams** to build an operating team from existing actors, including
people. The operating team determines who can work on a project. Runtime teams
connect PMs, workers and reviewers to their tools. See
[project teams and model selection](human-teamwork.md#choose-who-can-work-on-a-project).

## Connect an agent

Open **Team**, then the **Connect** tab. Choose the destination in the **Team**
selector. **Create team** asks for a name and opens setup for the team's primary
PM. The team is saved once the server configures that PM, while the runtime
connection may still be pending. **Members** lists people and agent profiles.
**Models** holds the workspace model catalog.

Connecting an agent needs the admin view. In a managed workspace, sign in with
an account that holds the owner or operator role. In a trusted-local workspace,
choose **Unlock admin view** and enter a one-time local admin code from the
server (`python -m app.cli.local_admin_code`). Applying the team setup is a
sensitive change, so it asks for a fresh sign-in or a new code once 15 minutes
have passed since the last confirmation. The browser never takes the admin key.
See [identity and recovery](identity-and-recovery.md#account-menu-and-the-admin-view).
Credential recovery and rotation require a configured server credential folder.

Then answer five questions:

1. **Role.** What the agent will do. **PM** plans the work, assigns it, and keeps
   the team moving. Connect the primary first when starting a team. Choose
   **Add another PM** to connect another registered PM. **Worker** does
   the tasks assigned to it and reports the evidence. **Reviewer** checks
   finished work against its acceptance criteria. The manifest calls this role
   `verifier`.
2. **Runtime.** Where the agent runs: **Pi with a local model**, or **Other**.
3. **Model.** Select an enabled binding on that agent. If needed, add a
   binding in the Models tab first.
   For Pi, choose the entry that matches the local model configured in Pi.
4. **Review.** Choose **Review change**. The server validates and plans the
   new connection using the saved team revision. When the team needs a
   replacement for an archived member, review names the slot being replaced.
   If a role package blocks setup, the wizard shows the affected agent and
   the exact package version.
5. **Connect.** Choose **Connect agent**. The server applies the one reviewed
   connection, preserves the other members and retains the agent's existing key.

After the connection is created, the page shows the skill package and a
configuration snippet for the runtime.

- Install the role package from the server skill catalog. The page shows its
  name, version, and SHA-256 digest.
- On the runtime host, load the registration key into `AGENT_API_KEY` from
  the private credential store. For earlier connections with a delivered key
  file, follow the displayed `WORKCHORD_CREDENTIAL_DIR` instructions instead.
- Check the server address in the snippet. A loopback address (`localhost`,
  `127.0.0.1`, `::1`) works only on the machine that runs WorkChord; on another
  machine it names that machine itself. For a runtime there, replace it with the
  WorkChord address approved for reaching this server from that machine. Before
  starting, run the connectivity check shown on the runtime host: it reads
  `/health`, which needs no key.
- Start the runtime with the snippet. It acknowledges onboarding with its own key.

The page then shows **Waiting for the runtime acknowledgement…**, and **Connected**
once the runtime has acknowledged. Use **Check connection** to look again.
A member is not routed work until its runtime acknowledges.

Use **Resume** to reopen a waiting agent's connection. If you have abandoned
that connection, choose **Remove from team** and review the named agent and
team before confirming. WorkChord revokes the connection and retains the
agent's history. Connect a replacement and transfer the primary role before
removing a primary PM. Reassign any projects the agent owns. To abandon the
entire team, use **Remove this team** and review its separate impact.

If the connection fails, the page explains why:

- **The server could not confirm the key was written.** The server created the
  member but disabled it. Retrying does not change that. Open **Advanced**, start
  from the current manifest, run the dry run, and confirm the credential
  replacement it offers for this member.
- **The connection was interrupted.** Retry the same request. It returns the
  original receipt and does not create a second agent.
- **The credential folder is not available.** Ask the operator to configure it,
  then review again.

## Change team settings

Open **Team → Agent teams**, then **Team settings** for the selected team.
**Rename team** changes its display name while links, runtime handoffs and
manifests continue to identify it by its saved team ID.

Use **Connection settings**, **Readiness** and **Members** to edit the team.
Open a member to choose its profile, runtime, models, role package and assignment
modes. Select **Review changes** to see saved and proposed values. Supply a
reason and approve the changes you want to apply. Changes that affect authority
ask for explicit confirmation. Use **Advanced JSON** to import or edit a
manifest in the same review flow.

## Connect more than one PM or harness

Use **Team → Connect → Add another PM** for independent project ownership.
Finish onboarding for that PM. In a managed workspace, give its agent principal
the project manager role. In **PM project ownership**, select the project and
its responsible PM. Selecting the primary restores the team's default. The
primary also handles team-wide work and tasks without a project.

Use **Transfer primary role** to choose another connected PM for team-wide
work. The previous primary becomes an additional PM. Projects with an
explicit owner keep that owner. WorkChord retains each assignment's issuing
PM and gives the current project owner the next decision. In a managed workspace,
the new primary also needs project manager access to each project it will manage.

Use **Attach a harness to…** when an existing PM will work from another
installation. Open the PM's **Harnesses** section, enter an installation name
and choose the harness and model binding. Every installation uses the PM's
assigned supplier account. Assign that account in **Team → Quotas** before
reporting usage from a registered harness. Create a separate PM for a harness
that uses another supplier account.

The enrollment grant is written to the private credential folder and expires
after 30 minutes. On the harness host, point `WORKCHORD_PM_KEY_FILE` at the
PM's original key file and `WORKCHORD_CREDENTIAL_DIR` at the private folder
containing the grant. Run the enrollment command shown in Team from your
WorkChord checkout. Repeat for the original installation so it can also
switch to a registered session. Enrollment leaves the existing writer in
control. Each registration has its own connection file.

### Switch the writing harness

Use the connection file made during enrollment. Read the current
`generation` and active installation before explicitly taking control.
For a PM that has never activated a writing session, the generation is zero.

```bash
.venv/bin/python scripts/api_keys/pm_harness.py status --connection-file "$CONNECTION_FILE"
.venv/bin/python scripts/api_keys/pm_harness.py activate --connection-file "$CONNECTION_FILE" \
  --expected-generation "$GENERATION" --session-file "$SESSION_FILE"
```

In the private runtime shell, export the session key from
`$SESSION_FILE` and start or reconnect the harness with its usual WorkChord
configuration. Use `AGENT_API_KEY` for the supplied adapters, the REST
`X-Agent-API-Key` header, or the MCP bearer credential.

```bash
set +x
export AGENT_API_KEY="$(cat "$SESSION_FILE")"
```

Reload WorkChord's current task, queue and receipt state before sending a
command. One installation can write per PM. Each activation expires after
12 hours. The other enrolled installations can read within the PM's grants.
For an interrupted activation, retry the same command with the same connection
file. For a changed generation, read status again before taking control.

After the first activation the shared PM key is for enrollment and existing
permitted reads. Use **Revoke** in the PM's Harnesses section to remove one
installation. Rotating the PM key invalidates every installation and writing
session. To recover after a role, binding or supplier account change, issue
a fresh grant and enroll with the current configuration.

## Advanced: apply a team manifest

Use the manifest path when you need to see and approve each change before it
applies. Open **Team → Connect** and choose **Advanced: apply a team manifest**
at the bottom of the page. The same server rules apply on this path, and it
can change more than one member at once.

### Prerequisites

1. Configure `WORKCHORD_ADMIN_API_KEY`.
2. Create an operator-owned credential sink directory, set its permissions to
   `0700`, and configure `AGENT_TEAM_CREDENTIAL_SINK_DIR`.
3. Set `AGENT_TEAM_CREDENTIAL_SINK_REF` to the non-secret reference prefix used
   by every member in the master.
4. Create and enable the provider-neutral model catalog entries referenced by
   the master. Provider credentials do not belong in the catalog or master.
5. Use immutable package identities from the server's agent skill catalog.
   Each role has its own package: `workchord-pm` for the controller,
   `workchord-worker` for workers, and `workchord-reviewer` for reviewers.

Start from
[`config/examples/agent-team-master.json`](../config/examples/agent-team-master.json).
The example defines a PM, a general-purpose worker, and an independent reviewer.
Set the server URL, runtime and credential references, and model catalog keys
for your workspace. Choose a specialist profile if the work needs one. A new
team on the same server needs a unique topology key, actor names, and runtime
and credential references.
The JSON Schema is not committed; generate it on demand with
`.venv/bin/python scripts/generate_agent_team_contract.py --output <path>`.

### Start from the current team or a template

The manifest editor offers two starting points without copying files:

- **Start from the current team** loads the applied master. If no team is
  applied yet, use a template.
- **Use template** loads a starter with a general-purpose worker, current role
  packages, and the first enabled model catalog entry. For a configured team,
  it uses that team's topology key and reuses the identities of its PM, first
  worker, and first reviewer when present. Before any team is applied, it uses
  `default-agent-team`.

`GET /api/agent/team-setup/starting-points` returns both (`current` is null
before any team is applied). Problems are listed with the manifest line they
refer to, and safe plan actions (no authority change, no confirmation) can be
applied together; the rationale is always typed by the operator.

The portable manifest uses `agent-team-master-v2` when it has
`additional_pms`. Give each additional PM a distinct actor key, actor name,
runtime reference and credential reference. `controller` names the primary
seat. Project delegation and harness registrations are configured on the
installation. The PostgreSQL autonomy charter uses its dedicated
single-controller v1 topology contract.

### Validate and plan

Validation checks canonical shape, secret exclusions, role and package
compatibility, model/profile references, server features, and the configured
credential sink:

```bash
.venv/bin/python scripts/api_keys/setup_agent_team.py \
  validate config/examples/agent-team-master.json
```

Read status to obtain the current topology revision, then request a plan bound
to that exact revision:

```bash
.venv/bin/python scripts/api_keys/setup_agent_team.py status

.venv/bin/python scripts/api_keys/setup_agent_team.py \
  plan config/examples/agent-team-master.json \
  --expected-revision 0
```

`POST /api/agent/team-setup/plan` takes the manifest,
`expected_topology_revision`, and an optional `expected_topology_key`: the key
of the team you mean to change. The manifest editor reads status again before
each dry run and sends both the key and the revision. The
`setup_agent_team.py plan` command sends the manifest's key and the expected
revision. Add `--review-team-settings` to review changes to connection settings
and readiness policy as an action you can approve independently.

A plan request can be refused with one of two `409` codes, and each has its own
recovery:

- `agent_team_topology_identity_mismatch`: the manifest names a different
  topology from the team you expect. This happens when `expected_topology_key`
  differs from the manifest's `topology_key`, or when you expect an existing
  team (a revision above 0) but no topology has the manifest's key. The refusal
  lists `draft_topology_key`, `configured_topology_keys` and, when sent,
  `expected_topology_key`. Reading status again does not help. Set the
  manifest's `topology_key` to the team's key (the editor offers this as one
  action), then validate and plan again. To plan a new topology instead, send
  `expected_topology_revision` 0.
- `agent_team_topology_revision_conflict`: the manifest names an existing
  topology, but its revision is no longer `expected_topology_revision`. The
  refusal lists `expected_topology_revision` and `current_topology_revision`.
  Read status for the current revision and request the plan again.

A plan request never changes the configuration.

Save the plan response. Its action IDs and digest are stable for the same
desired and current state. Inspect every action. Adoption, replacement,
disablement, and other authority-changing actions require deliberate review;
the service never converts absence from a manifest into a hard delete.

### Apply selected actions

Apply only exact reviewed action IDs. There is intentionally no bulk
"apply everything" operation:

```bash
.venv/bin/python scripts/api_keys/setup_agent_team.py \
  apply config/examples/agent-team-master.json \
  --plan /secure/operator/agent-team-plan.json \
  --approve create-primary-pm \
  --approve create-worker \
  --idempotency-key agent-team-approved-20260728
```

Use `--confirm ACTION_ID` as well as `--approve ACTION_ID` for an action whose
plan says confirmation is required. Keep the same idempotency key when
resuming an interrupted request. Reusing it with different inputs fails
closed.

The server resolves each stable actor name and verifies the registered profile,
role, bindings and quota coverage. Review the resolved IDs before approval.
For a replacement, register the new identity first. An adoption preserves the
existing key. If a separate credential rotation has uncertain delivery, use
the recovery action shown for that member.

### Start and acknowledge runtimes

Each configured member's status includes a secret-free handoff with:

- topology and logical actor keys;
- the resolved server-owned actor ID and role;
- server URL and required features;
- immutable package version and checksum;
- profile and binding revisions;
- supported assignment modes and startup instructions;
- the `runtime_instance_id` the server issued for this member's runtime;
- the external credential reference.

The operator delivers the handoff and supplies the existing key separately
through a secure process. The runtime checks the
package checksum, starts with the restricted onboarding identity, and posts
the exact handoff acknowledgement to:

`POST /api/agent/team-setup/onboarding/acknowledge`

Only that acknowledgement is accepted during onboarding. Normal
authentication, roster, assignment, and work operations reject the identity
until the acknowledgement matches the current topology revision, actor,
package, profile, model bindings, features, and assignment modes. Successful
acknowledgement activates the actor. Repeated failed acknowledgements are
rate-limited.

### Identify the runtime instance

The handoff carries a `runtime_instance_id`, and the acknowledgement returns it
in a field of the same name. The server records it with the acknowledgement,
so a runtime that did not receive this handoff cannot acknowledge in the
member's place without the difference being recorded. An acknowledgement that
names another identity is refused with `agent_team_ack_runtime_instance_mismatch`
and is not stored.

The server draws the identity at random, and draws a new one each time a
credential delivery succeeds: when a member is created, when a replacement actor
is delivered its credential, and when a credential is recovered. It is stored with
the member and does not depend on the delivery receipt, which a sink may derive
from fixed inputs. A member that existed before the upgrade is issued its own
random identity by the migration, so every handoff names one; an acknowledgement
that predates it carries none and stays valid. The runtime acknowledges again with
a new identity. The identity is an opaque label, not a secret and not a proof: a
runtime that holds a copy of the handoff can return it. It tells apart the
handoffs the server issued, and it makes a change visible.

A refused acknowledgement is recorded in its own short transaction, so the
record survives the failed request. It is audited like the acknowledgement itself
and counts against the attempt limit. A member whose issued identity is missing
(which the migration and member creation prevent) has no handoff, and its status
names the blocker `runtime_instance_not_issued`; the rest of the team's status is
still returned.

The server feature `runtime-instance-identity-v1` states how a runtime that does
not send the field is handled:

- A runtime that lists the feature in its acknowledged `server_features` must send
  the identity. Without it the acknowledgement is refused with
  `agent_team_ack_runtime_instance_missing`.
- A manifest may list the feature in `required_server_features`. A runtime must
  then list it, and so must send the identity.
- Otherwise an acknowledgement without the field is accepted exactly as before.
  Its digest does not change, and the identity reads as unknown. That covers every
  acknowledgement recorded before the upgrade, which stays valid.

Member status adds `runtime_identity` for each member:

- `state` follows the stored acknowledgement alone. It is `unknown` (no
  acknowledgement, or one without an identity), `current` (the acknowledgement
  returned the identity the handoff now carries), `changed` (the same, after
  another identity, or none, held the seat; or the runtime stopped sending one) or
  `stale` (the acknowledgement returned an earlier identity than the handoff now
  carries).
- `expected_instance_id` is the identity the handoff now carries;
  `acknowledged_instance_id` is the one in the stored acknowledgement.
- `previous_instance_id` and `changed_at` say which identity was replaced and
  when.
- `refused_instance_id` and `refused_at` are set while a refusal is recorded: a
  runtime returned another identity and was turned away. A refusal is not a state.
  It is shown beside the state the acknowledgement gives, and an acknowledgement
  that carries the issued identity, including a repeat of the stored one, clears it.

An acknowledgement that carries an identity other than the one the handoff now
carries is stale, so a runtime that was replaced stays out of dispatch until the
new runtime acknowledges. The Connect page and the team setup member cards show
the same state, and the setup report does not list identities.

### Declare tool capabilities

A member may list the tools it expects each model binding to offer in the
optional `declared_tool_tags` object, keyed by model binding key (for example
`{"implementation-default": ["host-shell"]}`). Reconciliation creates bindings
with no tool tags whatever the manifest declares, so a declaration is a
reviewable intent, not a capability. Routing reads only the tags on the binding
itself and keeps reporting `model_tool_missing` for work that needs a declared
but unverified tool.

Member status lists `declared_tool_tags`, the `unverified_tool_tags` that the
binding does not carry yet, and a `tool_capability_next_action`; the handoff's
startup instructions name the same tools, and the team `next_action` points at
them. To verify a capability, the operator adds the tag to the binding with a
binding edit once it has been confirmed on the runtime. The edit moves the
binding revision, so the runtime acknowledges the new revision before the
member is ready again. Adding a declaration to a live team is a member-contract
change, so the runtime acknowledges it again, and the later binding edit needs
another acknowledgement. The declaration is not an acknowledgement and never
adds a tag by itself.

### Interpret status

`GET /api/agent/team-setup/status` and the MCP
`agent_get_team_setup_status` tool share the same backend-derived projection.
Operators may select a topology; a PM can read only its bound topology.

- `configured` means desired server objects exist.
- `onboarding` means at least one required runtime has not acknowledged its
  exact handoff.
- `runtime_ready` means configuration and current revision-bound handoff checks
  pass for required members. It does not establish provider availability or
  independent model attestation.
- `blocked` includes stable blocker codes and an operator next action.
- `connection_state` describes observed freshness.
- `availability_unknown` is intentional without independent runtime/provider
  observations. Concrete task eligibility uses queue, capacity and binding
  checks and remains separate from availability. Advisory runtime
  observations (see below) do not change it.

### Record advisory runtime observations

An independent observer, such as a dashboard paired as a read-only observer,
records what it saw of a runtime session with POST `/api/agent/observations`:
the kind (`session_active`, `session_idle`, `session_ended` or
`model_observed` with the observed model), the harness kind and session ID, the
time it observed it, an idempotency key, and optionally the task, run or actor
it concerns. Only a paired observer or an operator may record one. A task or run
must be readable by the observer, and an observer names an actor only through a
run or assignment of such a task. Repeating a key with the same content returns
the first observation; different content is refused. Each observer may record
`AGENT_OBSERVATION_HOURLY_LIMIT` observations per hour (600 by default).

Observations are advisory. Recording one writes only its own row: no actor,
`last_seen_at`, queue revision, assignment, run, task event, topology member or
webhook changes, and no routing, readiness, assignment or work decision reads
them. Status and report keep `availability_unknown`. People, observers and
operators read them with GET `/api/agent/observations`, limited to the tasks
they can see; agent keys cannot read them, so agents cannot steer on them.
Operators remove observations older than `AGENT_OBSERVATION_RETENTION_DAYS` (30
by default) in bounded batches with POST `/api/agent/observations/cleanup`.

Routing previews and every exact-actor assignment, reassignment, verification,
rework, and recovery command enforce the caller's current topology revision
and runtime-ready membership. A topology change invalidates stale routing
evidence.

### Which actors are runtime-ready, and what a refusal tells you

An actor is runtime-ready when it matches its declared role, scopes, profile
and model bindings, its runtime handoff is issued, its current runtime
acknowledgement (package, profile and model-binding revisions, runtime instance
identity) is recorded, its credential is delivered, it is enabled and active,
and it polled its queue within the topology's
`maximum_runtime_staleness_seconds`. Polling is what keeps an actor present: an
actor that stops polling becomes stale and is no longer ready. `blocker_codes`
name what is missing.

Execution dispatch, rework and recovery depend on the team as it is today: the
actor that receives the work must be runtime-ready, and enforced model-aware
dispatch of execution work needs the whole topology ready.

Verification is judged by the selected verifier. While the whole team is not
ready, a model-aware verification assignment or preview, and the verifier's
verdict, are allowed when

- the verifier is a runtime-ready member of the caller's team;
- the caller is bound to that team and holds every readiness condition except a
  recent poll (a caller that is acting right now need not have polled lately,
  but a disabled, drifted, unacknowledged or not-yet-ready (for example
  onboarding) caller is refused); or the caller
  is bound to no team and has authority over the task's project, in which case
  the verifier's own team is used.

A verifier that is not present, or is outside the caller's team, is still
refused. In `trusted_local` mode with no authority set (the single-user local
mode) a caller bound to no team is treated as having authority over every
project. A verification preview that names no `focus_actor_id` lists every
candidate and keeps the whole-team requirement.

Two refusals say who is missing instead of leaving the cause to be guessed.
`agent_team_actor_outside_topology` (an exact actor that is not a runtime-ready
member) and `model_aware_routing_preview_unavailable` (routing unavailable
because the team is not ready), and for a verification assignment also the
enforced-dispatch refusal, carry:

- `readiness_rule`: the rule above, with the staleness limit in seconds;
- `maximum_runtime_staleness_seconds`;
- `non_ready_actors`: one row per declared actor that is not runtime-ready,
  with `actor_id`, `actor_key`, `role`, `connection_state`, `blocker_codes`,
  `last_seen_at` (its last queue poll), `last_ready_at` and
  `blocks_this_request`.

Only a team the caller belongs to is described, or, for a caller bound to no
team, the verifier's team when the caller has authority over the task's
project. A preview checks the caller's scopes, identity and the task before it
says anything about a team.

`last_ready_at` is the last poll while the actor was otherwise ready. It is set
only when a recent poll is the only thing missing (`runtime_stale`), where it
equals `last_seen_at`; otherwise it is `null` and `blocker_codes` say why.
`blocks_this_request` is true for the actors whose absence caused that
refusal: the exact actor for an assignment, the verifier (and a caller that is
not ready) for a verification preview or assignment, and every non-ready actor
otherwise.

### Read the team and its runtime references

`GET /api/agent/team-setup/topology` and the MCP `agent_get_team_topology` tool
return who is on the team: each member's actor key and ID, name, role, profile,
lifecycle, whether it is runtime-ready, its model binding keys, and its
`runtime_ref`, so a reader can tell which runtime runs which actor. They never
return a `credential_ref`, a handoff or an acknowledgement payload. Agent keys
read on the status rule: an operator any topology, a PM only its bound one.
Without an agent key, people with a workspace role, a trusted-local browser, a
paired observer of such a person, and operators may read it; a project role
alone does not admit a person, because the team is workspace-wide. Pass
`topology_key` to choose a topology; otherwise the first one is returned.

### Drift, adoption, rotation, and rollback

- Safe mutable drift produces an update action.
- An unmanaged actor with the declared stable name produces an explicit
  adoption action; WorkChord does not silently take ownership.
- Immutable identity or uncertain credential state produces a replacement
  action requiring confirmation.
- Identity replacement uses a new stable `actor_name`, `runtime_ref`, and
  `credential_ref`. The previous actor is disabled and retained with its
  assignments, runs, and audit evidence.
- Credential recovery keeps the actor identity but changes only
  `credential_ref` to a new sink reference. This avoids overwriting a
  potentially delivered one-time key whose outcome is uncertain.
- Members omitted from desired state produce disable proposals. Historical
  actors, receipts, assignments, and runs remain intact.
- Read scopes an owner granted to a member's actor beyond its scope preset
  (`admin:read` among them) are not drift: the plan names them in a
  `keep_extra_scopes` note and every apply keeps them. Privileged extras
  (`admin` and every scope that writes or executes) need your confirmation.
  Until you confirm keeping them, the plan names them in a
  `privileged_extra_scopes` note, the member's status reports
  `actor_scope_mismatch`, and the member's action is an update (or adoption)
  that drops them, even when its manifest entry is unchanged. Confirming the
  member's `keep_extra_scopes` action, alone or in the same apply, keeps them
  and is remembered for that member: later plans list them in the
  `keep_extra_scopes` note and later applies keep them. Extras are removed only
  through the confirmed `revoke_extra_scopes` action, which also forgets the
  confirmation, so a scope granted again is asked about again. A confirmation
  is also forgotten by the next plan or apply once the actor no longer holds
  the scope, even when it was removed outside team setup. Every extra
  scope an apply keeps or removes is recorded in the command audit as
  `agent_extra_scopes_kept` or `agent_extra_scopes_revoked`.
- A PM agent is never routed execution, rework or recovery work, so it may not
  hold `work:execute`: creating a PM actor with it, or changing an actor's role
  or scopes so that a PM holds it, is refused with `pm_work_execute_refused`.
  A PM member whose actor still holds it gets a `pm_holds_work_execute` plan
  note instead of a keep offer; an update or adoption drops it even when a keep
  is confirmed, and the `revoke_extra_scopes` action removes it without other
  changes. The actor roster reports such an actor with the same warning code.
- Package, profile, binding, credential-delivery, acknowledgement, and
  connection drift remain separate status evidence.
- Duplicate per-model profiles of one agent can be merged by an operator in
  the profile drawer on the Team page (`GET
  /api/team-member-profiles/{id}/merge-preview?source_profile_id=...`, then
  `POST /api/team-member-profiles/{id}/merge` with the preview's digest,
  revisions and a reason). The preview lists every conflict, and the capacity
  rows, agents and tasks that move; a blocking conflict, such as two rows of
  the profiles in one iteration, must be resolved first. The merged profile
  stays as a tombstone that points to the survivor and takes no new work or
  links. Naming it as the profile of a capacity row or agent, as the owner of a
  project, initiative or task, as a reviewer, or in a sign-in link, and
  editing it or its availability, are refused with `profile_merged`, which
  names the survivor. When both profiles have a seed key, the merged profile
  keeps its key: point the manifest members that used it at the survivor's key
  before the next apply, or the moved actors report `actor_profile_mismatch`.

#### Move reviewers to the reviewer package

Reviewer members (the `verifier` role) must use the `workchord-reviewer`
package; validation rejects a reviewer that still declares `workchord-pm`. To
upgrade an existing team:

1. Upgrade the server so its skill catalog lists `workchord-reviewer`.
2. In the master, set each reviewer's `skill_package` to the
   `workchord-reviewer` name, version, and archive checksum from that catalog.
3. Validate and plan, review the action proposed for each reviewer, then
   apply it.
4. Install the reviewer package in each reviewer runtime and acknowledge the
   new handoff. Reviewers stay out of dispatch until they acknowledge it.

Until step 3 is applied, a team stored before the upgrade stays readable.
Status reports `stored_contract_outdated` on the topology, on the master step,
and on each member whose stored contract no longer meets the role rules. Those
members get no handoff, cannot acknowledge
(`agent_team_ack_contract_outdated`), and stay out of dispatch; the other
members are unaffected. The plan replaces each outdated contract with an
ordinary update action that keeps the actor, its credential, and its bindings.
After a partial apply, a member whose update was not yet approved keeps its
outdated contract and is still reported this way. A member whose credential
delivery is pending or uncertain is brought up to date by its credential
recovery: on an outdated contract, recovery accepts the new `credential_ref`
together with the role-governed fields (`scope_preset`, `assignment_modes`,
`skill_package`) of the current master, and nothing else.

Export the bounded aggregate setup report through
`GET /api/agent/team-setup/report` or the operator CLI. It contains the topology
revision and digest, lifecycle and current-work counts, reconciliation receipt
counts, blocker codes, and an explicit `availability_unknown` dispatch context.
It contains no member handoffs, runtime endpoints, external references, or
credential values; runtime references are read through the topology read above:

```bash
.venv/bin/python scripts/api_keys/setup_agent_team.py \
  report --topology-key default-agent-team \
  > /secure/operator/agent-team-setup-report.json
```

The report conforms to `agent-team-setup-report-v1`; generate its JSON Schema on
demand with `.venv/bin/python scripts/generate_agent_team_report_contract.py --output <path>`.
Use `status` when an
authorized operator needs the per-member reconciliation and runtime-handoff
view. Neither projection claims task-contextual availability.

To stop dispatch without erasing history, approve the proposed disable actions
or set the deployment routing mode to `off`. Correct the master or external
runtime, request a fresh plan against the latest topology revision, and apply
only the recovery actions. Never edit topology tables or actor lifecycle state
directly.

### Credential and evidence handling

Do not place API keys, provider credentials, credential values, prompts,
environment dumps, private endpoints containing credentials, or raw logs in a
master, plan, handoff, status payload, screenshot, task, or commit. Protect the
credential sink directory and its backup policy independently from WorkChord.
Setup receipts and events contain only bounded identifiers, revisions,
digests, blocker codes, and non-secret references.

For external model startup, exact assigned execution, fenced recovery, review
and usage evidence, follow the [external runtime guide](external-agent-runtime.md).

## Send a reason in any language

Many agent commands, among them team, model, planning and recovery commands,
take their reason in `X-Agent-Rationale`. A header value travels as Latin-1, so
send it like this:

- A reason of printable ASCII goes in `X-Agent-Rationale`, as it is.
- Send any other reason as `X-Agent-Rationale-Base64`: the base64url form
  (RFC 4648 section 5), without padding, of the reason's UTF-8 bytes. Send
  `X-Agent-Rationale` with an empty value beside it.

```bash
REASON=$(python3 -c 'import base64, sys; print(base64.urlsafe_b64encode(sys.argv[1].encode()).rstrip(b"=").decode())' \
  "Проверено вручную")
curl ... -H "X-Agent-Rationale;" -H "X-Agent-Rationale-Base64: $REASON" ...
```

`curl` sends a header with an empty value when its name ends in a semicolon, as
above; `-H "X-Agent-Rationale: "` sends no header at all.

The server applies the same rules to the decoded text as to a plain value: 1 to
2000 characters (Unicode code points), no control character from U+0000 to
U+001F and no U+007F, and no space at either end. In addition it refuses:

- `agent_rationale_malformed`: the value is not unpadded base64url of valid
  UTF-8, the header is sent twice, `X-Agent-Rationale` beside it is not empty,
  or, on the two reconciliation routes where `X-Agent-Rationale` is optional,
  it is missing.
- `agent_rationale_unprintable`: the text holds a C1 control, a line or
  paragraph separator, or a bidirectional embedding, override or isolate
  control.

A request without `X-Agent-Rationale-Base64` is read as before: whatever
`X-Agent-Rationale` holds is the reason, even if it looks encoded. Letters
outside ASCII that are sent there as raw UTF-8 bytes are read as Latin-1, so
such a reason is stored as other characters or refused. A server older than this header refuses the empty reason and stores
nothing.

The scripts `scripts/api_keys/setup_agent_team.py` and
`scripts/model_cards/explorer_cards.py` choose the header for `--rationale`
themselves and change no character of it.

A reason of 2000 characters can take about 10 700 bytes in the header. The
nginx configurations shipped with WorkChord take header lines of up to 16 KB.
A proxy of your own needs room for such a line too: nginx takes 8 KB unless you
set `large_client_header_buffers 4 16k;`. A proxy with a smaller limit answers a
long reason with its own error, and the page can only say that the request
failed.

## Check admin screens as an agent (read-only)

An agent that has to look at admin screens, for example to check a settings
page or the model catalog after a change and take a screenshot, can open them
in a browser with its own key. It never needs the admin key, and nothing it
does in that browser can change the workspace. This works the same on a demo
or trusted-local workspace and on a managed one.

1. An owner or workspace admin grants the agent the `admin:read` scope beside
   the scopes it already has (keep `planning:read` so ordinary pages load):

   ```bash
   curl -sS -X PATCH "$WORKCHORD_URL/api/agent/actors/$ACTOR_ID" \
     -H "X-Admin-API-Key: $WORKCHORD_ADMIN_API_KEY" -H "Content-Type: application/json" \
     -H "X-Command-Reason: Let the agent check admin screens" \
     -d '{"scopes": ["planning:read", "admin:read"]}'
   ```

   `X-Command-Reason` takes plain text in Latin-1 only, because that is all a
   header value can carry. Send a reason in another script, for example
   Russian, as `utf-8''` followed by its UTF-8 bytes percent-encoded; the
   server decodes it and stores the reason as written. A reason, plain or
   decoded, must be a single line of printable text: a broken encoding, or a
   reason with a control character, a line break or a bidirectional control,
   is refused with `command_reason_malformed`:

   ```bash
   REASON=$(python3 -c "import sys, urllib.parse; print(\"utf-8''\" + urllib.parse.quote(sys.argv[1], safe=\"!#\$&+^\`|\"))" \
     "Дать агенту проверить экраны администратора")
   curl ... -H "X-Command-Reason: $REASON" ...
   ```

2. The agent exchanges its key for a read-only browser session:

   ```bash
   curl -sS -X POST "$WORKCHORD_URL/api/auth/agent-admin-session" \
     -H "X-Agent-API-Key: $WORKCHORD_AGENT_API_KEY" -c agent-session.cookies
   ```

   The answer gives the expiry (`expires_at`) and `"renewable": false`, and the
   session arrives as the `workchord_session` cookie (path `/api`). An agent key
   without `admin:read` is refused with `agent_scope_required`.

3. The agent puts that cookie into the browser it drives (for example
   Playwright's `context.add_cookies`, with the domain of the workspace and path
   `/api`). A browser page on the workspace can also ask for the session itself
   with a same-origin `fetch` POST to `/api/auth/agent-admin-session` carrying
   the `X-Agent-API-Key` header; the browser then stores the cookie.

4. The agent opens the screen to check. Before taking a screenshot it confirms
   the banner **Read-only admin view (agent)** at the top of the page and the
   matching state in the page header. Settings sections, the model catalog and
   bindings show read-only: their editing controls are disabled and described by
   the read-only note, and every "Unlock admin view" control is disabled. Admin
   surfaces that the scope does not read stay locked and say so.

5. When done, the agent signs out (`POST /api/auth/logout` from the page, or
   simply discards the browser context).

What the session can and cannot do:

- It reads what the agent's key reads, plus the admin reads that `admin:read`
  allows. Secrets and credential-shaped values are removed from those answers,
  and each admin read is recorded in the command audit as `admin_read` with the
  agent and the session. The session's creation is recorded as
  `agent_admin_session_created`.
- The server refuses every request except reads and the session's own sign-out
  with `read_only_credential`, whatever the page sends. It cannot be renewed,
  cannot unlock the admin view, cannot take an admin key, and cannot be combined
  with another credential in the same request. An agent that also holds the full
  `admin` scope still gets only the read-only view in this session.
- It lasts `AUTH_AGENT_ADMIN_SESSION_SECONDS` (30 minutes by default; at most 30
  minutes, at least one minute) and then ends; ask for a new one. Removing
  `admin:read` from the agent, or disabling it, ends the session on its next
  request.
- On a trusted-local workspace an ended session leaves an ordinary local
  browser, which can change work. Check for the banner before relying on a
  screenshot, and close the browser context when the check is over.
