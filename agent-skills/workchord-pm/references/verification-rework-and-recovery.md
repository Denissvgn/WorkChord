# Verification, Rework, and Recovery

Use this reference to route resolved work to an independent reviewer, follow its verdict and rework handoff, recover stale execution, and publish durable project updates. The reviewer's own checks live in the `workchord-reviewer` skill; a PM agent never records Accept or Request changes.

## Contents

- [Route work to review](#route-work-to-review)
- [Handle model evidence and escalation](#handle-model-evidence-and-escalation)
- [Read the verdict](#read-the-verdict)
- [Choose a human or operator review route](#choose-a-human-or-operator-review-route)
- [Close work with its delivery trace](#close-work-with-its-delivery-trace)
- [Close out a release](#close-out-a-release)
- [Move tasks through their statuses](#move-tasks-through-their-statuses)
- [Record acceptance on closed work](#record-acceptance-on-closed-work)
- [Gate every merge on the head's CI run](#gate-every-merge-on-the-heads-ci-run)
- [Merge pull requests that share regenerated files](#merge-pull-requests-that-share-regenerated-files)
- [Deliver several tasks as one batch](#deliver-several-tasks-as-one-batch)
- [Return work for rework](#return-work-for-rework)
- [Decide before another round](#decide-before-another-round)
- [Acceptance matrix](#acceptance-matrix)
- [Reconcile the pull request and replace unattributable work](#reconcile-the-pull-request-and-replace-unattributable-work)
- [Supersede work another task already delivered](#supersede-work-another-task-already-delivered)
- [Record who executed work delivered outside recorded runs](#record-who-executed-work-delivered-outside-recorded-runs)
- [Follow a verification refusal's next step](#follow-a-verification-refusals-next-step)
- [Recover stale or inconsistent execution](#recover-stale-or-inconsistent-execution)
- [Take work from disconnected or disabled agents](#take-work-from-disconnected-or-disabled-agents)
- [Triage discoveries](#triage-discoveries)
- [Publish project updates](#publish-project-updates)
- [Complete the phase contract](#complete-the-phase-contract)

## Route Work to Review

A preliminary `reviewer-feasibility` read cannot approve a submitted revision.
Always verify the current candidate and its actual contributors. Before
requeueing a released attempt, repeat the [reviewer check](assignment-scheduling-and-delivery-control.md#check-reviewer-feasibility)
with the exact executor and verifier bindings. Use only a `current` retained
estimate. For `review_required`, inspect `review_reason`, the prior hours,
reviewer and timestamp. For `never_reviewed`, gather evidence first. Refresh
the exact retained revision and current task version, then use
`agent_estimate_retained_work` with an audited PM decision. Historical hours
cannot authorize a retry or override a planning warning.

When the server advertises `scoped-review-evidence-v1`, a workspace operator can attest a source packet for the exact submitted commit, reviewer and model binding. For checked Git and test evidence, the operator also records each named offline test and its result digest. Keep `host-shell` in the worker requirements. For a source-only review, explicitly set `required_model.allow_source_only_review=true` in the immutable assessment. Give its ID to the independent operator as `expected_assessment_id`. Obtain the current routing assessment and the operator's receipt, then pass its `event_id` as `review_evidence_id` on the verification preview and assignment. Use the same explicit `review_binding_id` in supervised mode or the same preview-selected binding in enforced mode. A positive preview is required. Follow the ordinary capacity, model and publisher checks. If the packet expires or ownership changes, request a fresh receipt.

For an existing review, include `review_assignment_id` with `review_evidence_id` on the preview immediately before a SHA-pinned merge. Match the returned `review_evidence.assignment_id`, `assignment_state`, candidate and packet digests against the held review. This readback validates the existing owner before ranking capacity for new dispatches.

To move verification to a different verifier who already has every required tool natively, without a scoped receipt, do not use the model-aware assignment update. That update rebuilds the preview without any receipt and overwrites the row's earlier `review_selection`. Cancel the old assignment and create a fresh verification assignment instead; the prior evidence and the receipt event are kept:

1. Re-read the old assignment and the reviewer's queue. Confirm it is still `queued` and note its `expected_queue_revision`.
2. Cancel it with `PATCH /api/agent/assignments/{assignment_id}` (MCP `agent_update_assignment`) using `state` `cancelled`, the current `expected_queue_revision`, and a `reason`. Cancellation does not need a receipt.
3. Run a verification routing preview for the new verifier with `POST /api/agent/tasks/{task_id}/routing-preview` (MCP `agent_preview_task_routing`), `purpose` `verification`, the current `assessment_id`, the current `expected_task_version`, and the new `reviewer_profile_id`. Omit `review_evidence_id` and `review_assignment_id`. The new verifier must be an eligible candidate for the exact binding with no `model_tool_missing` or other exclusion.
4. Create the fresh assignment with `POST /api/agent/assignments` (MCP `agent_create_assignment`) using `purpose` `verification`, the new `actor_id`, the current `expected_task_version`, and the exact `review_binding_id` and `reviewer_profile_id` in supervised mode. Do not set `review_evidence_id`. In enforced mode, use the model-aware create body with the signed preview from step 3.
5. Re-read the new assignment and confirm its `review_selection` names the new verifier and the submitted candidate.

If the new verifier needs a scoped receipt to meet a tool requirement, it is not eligible for this route; request the receipt first.

1. Confirm the task is Implemented (`resolved`), no run remains active, and no worker still holds a live execution lease.
2. Choose a reviewer actor with the `verifier` role who did not do or report this work. Require a person or a separately scoped reviewer when independence cannot be established; the server refuses a non-independent verdict with `independent_review_required`.
3. Confirm the typed brief, criterion progress, artifacts, and delivery trace are current enough to review: the task carries its branch, commit, and pull-request links (for a commit range without a pull request, the submission gives its base and head instead of the pull request), or the submission states in `delivery_trace.none` why no repository changed. When `task.brief` exists, evidence from an older `brief_revision` or `artifact_revision` cannot support acceptance; return incomplete submissions to the worker through recovery instead of routing them to review.
4. Name the rework owner in the assignment reason when it should differ from the worker who submitted; otherwise the reviewer hands rework back to that worker.
5. Write the rest of the handoff in the same `reason`: the actual implementer and every other contributor to the commits, each with the model and client it reported (the list from step 5 of [Route models across a batch](#route-models-across-a-batch)), the base and head to review as full commit IDs, and your questions from [Name the risks for the reviewer](#name-the-risks-for-the-reviewer). A reviewer stops when the actual implementer is not named.

Create a verification-purpose assignment only after the task is `resolved`, its
execution run is terminal, and its claim is released. Under
`model-aware-routing-v1`, request a fresh verification-purpose routing preview
against current independent actors and bindings. Resolution advances the task
version, so first read the current assessment and bounded history; create
exactly one assessment for the resolved task version when none is current,
preserving or strengthening the prior review floor and capability envelope
unless new authoritative evidence justifies another change. The verifier named
in the earlier assessment or execution preview was policy evidence, not
reserved capacity. Bind the resulting assignment to the exact verifier,
current task/run/assessment versions, selected binding, and fresh preview
digest. Rank verification work in the verifier's own queue by explicit review
rank and task priority; do not place it in an implementation queue or reserve
execution capacity while the task is still active.

### Name the risks for the reviewer

Read the diff and the worker's `cases`, `risks`, `gaps` and `consumers` before you
hand the work over, and turn what you find, a missing list included, into
questions. A risk that you only
think, or that you mention as a remark, is easily passed over.

| What you see | Ask |
| --- | --- |
| A doubt, yours or the worker's | Does the result still hold in that case, and which check shows it? |
| An incidental change: a file or a behavior that the brief does not name | Which criterion needs this change, and what else uses it? |
| Sensitive behavior: access rights, secrets, deleting or migrating data, retries and concurrent use, a public interface, cost | What happens when it is refused, interrupted, repeated or called by someone without the right? |

- Name the place and the criterion in each question, or say that no criterion
  covers it.
- Ask openly. Do not write the answer you expect, and do not ask for a
  confirmation.
- Say that the questions do not limit the review. When you see no particular
  risk, write that instead of leaving the questions out.
- Ask again about the later commits when work comes back to the reviewer.

## Handle Model Evidence and Escalation

When a project requires a different model publisher for review, dispatch a
verification actor whose profile and publisher allow it to review every
contributing implementation attempt. The server compares historical run
receipts, including interrupted or reworked executions. A supervised
verification assignment can select a specific eligible binding with
`review_binding_id`. The returned `review_selection` identifies the selected
reviewer, submitted candidate and contributors. Use the current task version
and the worker's own submission evidence.

When the server advertises `review-provenance-v1`, an eligible independent
reviewer can return a defective or unavailable candidate for rework.
`review_selection.acceptance_blockers` lists problems with accepting that
candidate. Both formal verdicts require an independently attributable
reviewer. Only a topology's primary controller acting as PM can use
`return_for_evidence: true` on released, resolved strict-project work. It
requires a previous fulfilled execution assignment with a successful,
claim-fenced run from the same team, the current ownership tuple and a
reason. This administrative action records zero verdicts. Cancel or finish
any outstanding verification assignment separately.

An owner performing manual work signs in, starts the task with
`start_manual`, writes current progress with at least one artifact link,
and submits with `resolve_manual` under the same human identity. Before
assigning a reviewer, check the manual execution and artifact receipt. The
server allows this route only when it can establish the human executor and
finds no agent execution assignments, runs or conflicting execution evidence.
The independent assigned agent still supplies its own observed model and a
known publisher. The human owner and workspace operator cannot give a formal
verdict on the strict project. When a resolved task cannot get a verified
agent verifier, do not ask anyone to switch `require_different_review_publisher`
off to close it: ask a signed-in workspace owner or operator to accept it as
owner (`POST /api/tasks/{task_id}/owner-acceptance` with a reason; in the web
interface, Work and review > Accept as owner). It is recorded as an owner
override in Review history, not as an independent review, and the policy stays
on. A person's ordinary Accept is refused with `verified_publisher_review_required`,
a `trusted_local` browser with no signed-in person cannot use the owner
acceptance, and an agent never does. An unverified owner name, a planned assignment
or an empty run list is insufficient. The administrative return command
requires a previous agent submission and cannot reopen human-only work.
Refresh existing verification previews after an upgrade.

Give the operator the affected task and run IDs and the named missing facts.
The operator can preview with
`POST /api/agent/model-catalog/execution-provenance/{run_id}/reconcile`
or `agent_reconcile_run_provenance(run_id)`. A retained acknowledgement can
be supplied for comparison with the original server digest. An apply request
uses `apply=true` and `expected_evidence_digest` from that preview. REST
also requires the `Idempotency-Key`, `X-Agent-Rationale` and
`X-Correlation-ID` headers. The MCP operator supplies `idempotency_key`,
`rationale` and `correlation_id`. Retain the returned source receipts and
operator event ID. A missing terminal model requires an authenticated final
checkpoint from the same execution fence. Older records with missing model
publisher evidence remain unresolved. Reconciliation preserves the run's
original model trust state.

For interrupted work, take the exact version, claim generation, live assignment
IDs and running run IDs from the recovery queue. The primary controller can
requeue an eligible worker on its own team. Outside enforced routing the
requeue issues a supervised recovery that can immediately offer
`start_assigned`. In shadow mode it may instead be refused with
`recovery_supervision_unavailable`; its `condition` says why
(`primary_pm_required`, `model_aware_history`, `reviewer_profile_ambiguous`,
`reviewer_profile_not_independent`) and nothing changed. Resolve that condition
or recover once routing is enforced. Under enforced routing, complete the
governed selection on the existing assignment when it reports
`routing_selection_pending`. Preserve any independent verification ownership.

Use `agent_get_execution_usage_summary` or `/api/tasks/execution-usage` for an
authorized project/iteration and stated observation window. Compare reports
with accepted task identities, rejection/reopen events and review/recovery
coverage. Unreported attempts and unknown costs remain visible; a succeeded
run is not an accepted outcome. Simulated reports have separate totals.
Worker-reported provider costs and immutable price-based estimates stay
separate, with no implicit currency conversion or live repricing. Optional
budgets are advisory comparisons for covered reports and do not authorize or
block execution. Independently reconcile actual provider receipts before
claiming measured delivery economics or pilot acceptance.

Read the execution assignment's selected binding and routing snapshot beside
the run's configured alias, binding ID/revision, observed resolved model, and
trust state. Keep the evidence classes distinct:

| Trust state | Meaning | PM response |
| --- | --- | --- |
| `matched` | Worker-reported model is consistent with the configured binding or an allowed alias | Continue only if all other evidence passes; label it self-reported, not attested |
| `mismatch` | Reported model materially differs from the selected binding | Stop verification/closure, preserve evidence, and use typed recovery or operator escalation |
| `unreported` | Required observed model data is absent | Stop model-aware acceptance and request supported runtime evidence or recovery |
| `unverifiable` | The server cannot compare the declaration and report reliably | Require supervised judgment; never call the model independently verified |

A normal PM must not edit or bypass a binding to clear a mismatch. Ask an
operator to reconcile configuration when catalog/binding metadata is wrong, or
use typed recovery/reassignment when the execution attempt is wrong. Keep
credentials, prompts, provider secrets, and raw runtime logs out of routing
evidence.

Escalate model capability only when run, review, or failure evidence is
attributable to reasoning, context, modality, or tool insufficiency. Record the
specific insufficiency and create a fresh assessment/preview before rework or
recovery. Access denial, missing credentials, unavailable dependencies,
rate-limited or down external services, scheduling conflicts, and invalid task
scope are non-model blockers: correct or escalate their actual cause without
buying a higher model tier. Never downgrade an independent/specialist review
requirement during rework. After repeated rejections, another model is one of the
choices in [Decide before another round](#decide-before-another-round).

## Read the Verdict

The assigned reviewer sends Accept (`pass`) or Request changes (`reject`)
through `POST /api/agent/me/reviews/verdict` or MCP `agent_submit_review_verdict`.
Check the receipt against the assignment. Match `review_assignment.id`,
`task_id` and `actor_id` to the independent reviewer and task. The assignment is
`state=fulfilled` after a closing verdict, and it stays live, with
`merge_approval` in the response, after a pass held for the merge. A pass returns `task.is_accepted=true` only when the task's delivery has
no pull request or WorkChord has verified the merge of its pull request. A pass
for a pull request that is not verified as merged returns `merge_approval`
instead; see [Wait for the merge before acceptance](#wait-for-the-merge-before-acceptance).
A rejection returns the task to Active. Follow the returned `rework_assignment`,
or inspect the reason codes in `rework_handoff` if the server holds rework.

Read `GET /api/tasks/{task_id}/timeline` and locate `agent.verification_verdict`
for that assignment and actor. Compare its `reviewed_task_version` to the
reviewer's `expected_task_version`, and its resulting `task_version` to the
receipt. Match the brief and artifact revisions, criterion evidence and any
reviewed candidate or packet digest to the submission.

Before reporting independent release acceptance, read
`GET /api/tasks/{task_id}/reviews/current`. A qualifying pass has
`kind=review`, `verdict=accept`, the reviewer's principal and the original
reviewed revisions and evidence. A same-head observation may advance the
projection's current task version while preserving that verdict. Review history
retains older decisions. Compare `accepted_tasks` and `acceptance_unknown_tasks`
from `GET /api/releases/{release_id}` with the task IDs from
`GET /api/tasks/metric-matches?release_id={release_id}&metric=accepted` or
`metric=acceptance_unknown`. A task closed without a review record shows
acceptance unknown, and a task whose pull request is not verified as merged is
not counted accepted. Report `kind=owner_override` separately.

Do not close partially accepted work. Split follow-up work only when the original criterion can be truthfully accepted without it; otherwise the reviewer requests changes on the current task.

### Choose a human or operator review route

For request fields, headers and refusal codes, see [Human review and acceptance](api-and-mcp.md#human-review-and-acceptance).

Each row is a `POST` under `/api/tasks/{task_id}` and applies to uncanceled
leaf work. In managed sign-in, project reviewers, project managers and workspace
owners or operators have review authority. Use an attributable person for an
independent review. In trusted-local mode a selected human profile can provide
that attribution. Assigned agent verifiers use their own verdict command.

| Route | Task state and result | Caller | Body fields in addition to the current versions |
| --- | --- | --- | --- |
| `/review` | `resolved`. Accept closes the task when delivery checks pass, or records `merge_approval` and leaves it `resolved` while the merge is pending. Reject returns it to `active`. | An independent person with project review authority where the project permits human review. A workspace operator can use an accountable override. Acceptance by the operator API key requires that override. | `verdict` (`accept` or `reject`), `reason` (1–8,000 characters), optional `evidence`. |
| `/acceptance` | `closed`, with no current recorded task acceptance. Records an acceptance actually given, advances the version and preserves status, dates and progress. | An attributable, independent person with project review authority, or an accountable operator. Under `require_different_review_publisher`, only a signed-in workspace owner or operator can record it, as `owner_override`. | `verdict` (`accept`), nonblank `reason` (up to 2,000 characters) and nonblank `evidence` of the earlier acceptance. |
| `/owner-acceptance` | `resolved`, with `require_different_review_publisher` enabled. Closes as `owner_override` when the remaining acceptance checks pass. A pending merge is refused with `delivery_merge_pending`. The exception covers the current revisions of that task and the project policy stays enabled. | A signed-in workspace owner or operator. The operator API key, agent keys, project-only roles, paired observers and trusted-local sessions without a signed-in owner or operator are ineligible. | Nonblank `reason` (up to 2,000 characters) explaining the exception, optional `evidence`. Omit `verdict`. |

An `/acceptance` record always needs an identifiable acting principal. Even
under the publisher policy a contributor needs an accountable operator
override. Signing in as an owner alone does not waive independence.

For all three bodies, read `GET /api/tasks/{task_id}` and send its `version`
as `expected_version` and its `brief_revision` and `artifact_revision` under
those same names. The version is a positive integer and the two revisions are
nonnegative integers. `evidence` is a string of up to 8,000 characters and
defaults to an empty string on `/review` and `/owner-acceptance`. Use it for
the basis of the decision. For new acceptance of a structured brief, the
executor's current completed progress supplies the criterion evidence separately.

- On `/review` and `/acceptance`, an accountable operator override uses both
  `X-Review-Override: true` and a written `X-Command-Reason` header, alongside
  the required body `reason`. This covers a contributing operator and is required
  for an operator API key to accept where the project permits it. The ordinary
  review override can waive independence and the criterion-progress check.
  An accepting override is recorded as `owner_override`.
- On `/owner-acceptance`, a contributing owner or operator must send
  `X-Review-Override: true`. The body `reason` supplies the recorded reason.
  Here the header waives only self-review independence. Current criterion
  evidence, the verified delivery merge, prerequisite and work-package checks,
  and replacement holds still apply.

Read `GET /api/tasks/{task_id}/reviews/current` after a recorded verdict or
acceptance. Match `reviewed_task_version`, brief and artifact revisions,
principal and verdict to the decision. For a held acceptance, match the
original version to `merge_approval.reviewed_task_version`. The closing review
can name a later version after the merge observation. Use
`GET /api/tasks/{task_id}/reviews` for history. An `owner_override` can count as
task acceptance. Independent release acceptance requires a qualifying
`kind=review` verdict and delivery evidence.

#### Worked example

An independent reviewer checks a resolved design task with completed criterion
evidence. The project permits human review. The newest submission identifies
the linked open delivery pull request and its current head commit. The reviewer
sends this body to `/review` using the task's current values.

```json
{
  "expected_version": 7,
  "brief_revision": 2,
  "artifact_revision": 3,
  "verdict": "accept",
  "reason": "The design satisfies the agreed criteria.",
  "evidence": "Checked the submitted design and the recorded result for each criterion."
}
```

The response carries `accepted_awaiting_merge`, `merge_approval` and
`merge_hold` with `reason=open`. The task stays Implemented with
`is_accepted=false` while it waits. This successful response records a held
decision. A `delivery_merge_pending` refusal on `/owner-acceptance` records
no such decision. Follow [Wait for the merge before
acceptance](#wait-for-the-merge-before-acceptance). Closure after a verified
merge still depends on the remaining acceptance checks. Confirm the closed
status and current verdict.

If the design brief also sets `owner_approval_gate: true`, even a closed and
accepted design leaves that decision gate waiting until the owner's approval is
recorded. On the owner's instruction, a workspace operator or the project's PM
agent records it on the design task with `POST /api/tasks/{task_id}/approvals`
(`agent_record_owner_approval`). Identify the approver by `approver_name`
or `approver_principal_id`, include the current `brief_revision` and
`artifact_revision` and give a body `reason` or `X-Command-Reason` header.
Use `GET /api/tasks/{task_id}/approvals` (`agent_get_task_approvals`) twice.
Read the design task to confirm the record in `approvals`. Then use the
dependent task's ID to confirm the design no longer appears in `waiting_on`.
See [Record an owner's approval](intake-planning-and-task-briefs.md#record-an-owners-approval).

For an older design already closed with acceptance unknown, use `/acceptance`
with that task's current versions, `verdict: "accept"`, a reason and evidence of
the earlier decision. The history gains an acceptance and the task stays closed.
For a resolved design under the publisher policy, an ordinary human review
returns `verified_publisher_review_required`. If the signed-in workspace owner
chooses the exception after WorkChord verifies the merge, the owner sends the
current versions and a reason to `/owner-acceptance`, omitting `verdict`. An
operator API key gets `owner_acceptance_required` on that route even if both
override headers are present.

### Wait for the merge before acceptance

A task is Implemented (`resolved`) until its delivery is accepted, and work
delivered by a pull request is accepted only after WorkChord verifies the merge.
Acceptance needs two things for the exact submitted candidate: the independent
reviewer's pass, and a merge that WorkChord verified from the provider. The merge
counts when the linked pull request carries a provider-confirmed merge into the
project's target branch (when it names one) at the submitted commit. A merge
flag from GitHub alone, a merged branch or a green check does not count, and a
merge never closes a task by itself.

- A pass sent before the merge returns `merge_approval` and the task's
  `merge_hold`. The task stays Implemented, the review assignment stays live and
  nothing is accepted. Do not report it as accepted.
- `merge_hold.reason` is one of `not_linked`, `draft`, `open`,
  `closed_unmerged`, `unconfirmed`, `wrong_target`, `stale_head` or
  `too_many_links`. Its `next_step` (`wait_for_delivery_merge`) says what to do and
  carries the catch-up route and tool. Link the pull request for `not_linked`, mark
  it ready or merge it for `draft` and `open`, [send the task
  back](#send-an-implemented-task-back-for-a-new-head) so that the worker submits
  again for `stale_head` or for a submission that names no commit, merge into the
  project's target branch for `wrong_target`, and reopen and merge it, or record a
  replacement task, for `closed_unmerged`. Once the pull request has merged, run
  GitHub catch-up (`agent_run_github_catch_up`) and read
  `agent_get_github_reconciliation`.
- After the merge, run catch-up, then read the reconciliation. When `merge_hold`
  is `null`, tell the reviewer that WorkChord recorded the merge. The reviewer
  closes the task from its approval with `agent_close_review_after_merge`. A
  person's or operator's approval closes itself when the merge is verified. You do
  not close it, and you never record the verdict. When the approval is `stale`,
  the submission, its evidence or the task changed, and the reviewer reviews the
  current submission again (see [Decide what later commits
  need](#decide-what-later-commits-need)).
  When the queued verification is stale after the merge, see [Renew and read
  review through the iteration CLI](#renew-and-read-review-through-the-iteration-cli).
- These routes close a task, so they are refused with `delivery_merge_pending`
  while the merge is not verified: a merge-close from an agent's approval, a
  status close that carries review evidence, and an owner acceptance. A person's
  Accept is not refused. It is kept as accepted, awaiting merge, as the next
  bullet describes. A rejection is never held for the merge. Work that has no pull
  request in its newest submission is not held.
- A person, the independent reviewer, can accept work whose delivery pull request
  is not merged yet with `POST /api/tasks/{task_id}/review`. WorkChord checks
  review authority, evidence and delivery prerequisites for the held acceptance.
  It checks the merge and any remaining open task prerequisites at closure.
  The response carries `accepted_awaiting_merge: true`, `merge_hold` and
  `merge_approval` with `approver_kind` `person`, and the task stays Implemented.
  An operator holds the same way with `X-Review-Override: true` and a written
  reason in `X-Command-Reason` (`approver_kind` `operator`). A contributing
  operator without the override is refused with `independent_review_required`,
  and a hold requested with an incomplete operator override is refused with
  `accountable_review_required`. A held acceptance requires an attributable
  identity (`attributable_reviewer_required`) and write access. A repeated accept
  of the same delivery by the same approver returns the first approval. A changed
  candidate makes the approval stale, as for an agent's. When WorkChord verifies
  the merge of exactly that delivery through the webhook or GitHub catch-up, it
  rechecks acceptance under the approver's current authority and closes the task. A
  person's close is recorded as a review. An operator's close is an owner
  override, so a release counts it as acceptance unknown. Nobody merge-closes a
  person's or an operator's approval; merge-close is only for the reviewer
  assignment's own approval. When the close is refused after the merge (the
  approver lost a role, a policy changed, a prerequisite is still open), the task
  stays Implemented, the approval stays pending and the timeline shows
  `held_acceptance_close_refused` with the code. Hand it to a person to review
  again.
- Report acceptance only from the current review
  (`GET /api/tasks/{task_id}/reviews/current` with `kind=review` and
  `verdict=accept`) on a task that is closed. A task closed before plain status
  closes were refused can show acceptance unknown, and an owner override is not
  independently accepted; see [Record acceptance on closed
  work](#record-acceptance-on-closed-work).
- Work that was closed before its pull request merged returns to Implemented with
  the task command `hold_for_merge`: `POST /api/tasks/{task_id}/commands` with
  `{"action": "hold_for_merge", "expected_version": <closed version>, "reason": ...}`.
  It needs project manage permission and has no MCP tool, so hand it to a person
  who has that permission. It keeps every progress, evidence and review record,
  clears the current acceptance and records who had accepted which version.
- On a server that does not list `merge-approval-receipt-v1`, the reviewer sends
  no pass until you or the runner report that WorkChord recorded the merge.

### Renew and read review through the iteration CLI

Where the coordinator runs `workchord-iteration`, the reviewer records its
assessment with `review` before the merge, and WorkChord keeps a passing assessment
of the open, ready pull request as the pre-merge approval; the coordinator names the
reviewer's journal as `review_journal` in the merge authorization. After WorkChord
records the merge of a reviewed pull request, run
`workchord-iteration review-renew --journal <run journal> --review-journal <reviewer journal>`
if the reviewer's queued verification is stale, then
`workchord-iteration review-status --journal <run journal> --review-journal <reviewer journal>`
to confirm acceptance. Run both in your own process with the project PM credential,
not the reviewer's or the coordinator's. `review-renew` reads the canonical
candidate, then cancels and replaces only its stale verification assignment, and it
holds until WorkChord records a matching provider observation: run GitHub catch-up
once first. The reviewer resumes `review` with `--authorize-verdict`. A command that
exits with status 2 is waiting for a review or a reconciliation, not refused. Read
the result, never infer acceptance from the exit status alone.

## Close Work With Its Delivery Trace

Every finished task leads to the code it produced. Before you report a task as
Accepted or count it toward a milestone, release, or
project update, read the task's external links
(`workspace_list_external_links` with `entity_type` `task`) and require one of:

- at least one GitHub `commit` or `pull_request` link, or, on a server without
  `work-delivery-links-v1` or outside GitHub, the same URLs in the run's
  artifact links; or
- a stated reason in the submission's `delivery_trace.none` why no commit or
  pull request exists, such as a docs-only change kept outside version control,
  an analysis, or a recorded no-change decision. Accept such work as in [Accept
  work without a pull request](#accept-work-without-a-pull-request).

When neither is present, the task is not finished. For work still to be
reviewed or in rework, ask the reviewer to request changes or the worker to
record the trace at the next submit. For work already Accepted, find the
commit or pull request in the repository by its `WC-<task-id>` key (the
`WorkChord-Task: WC-<task-id>` commit trailer or the `wc-<task-id>` branch name)
and link it with `workspace_create_task_github_link`; when you cannot find it,
report the gap in the project update instead of inventing a link. Add a link
yourself only while the task has no queued or running assignment, a review
included: a link changes the task version, so the worker's submit fails as a
scope change and a queued review cannot record its verdict. Link the pull request
of finished work before the task closes, as described next.

### Link before you close

1. Link the delivery pull request to the task with
   `workspace_create_task_github_link` (`POST /api/tasks/{task_id}/external-links/github`).
2. Run GitHub catch-up (`agent_run_github_catch_up`) and read the reconciliation
   (`agent_get_github_reconciliation`). The pull request's entry must show
   `state` `merged` into the project's target branch (`target_branch`) with a
   populated `merge_commit_sha`, and `merge_hold` must be `null`.
3. Only then does the task close, and only from the reviewer's pass or its
   approval (see [Wait for the merge before
   acceptance](#wait-for-the-merge-before-acceptance)). Do not close, or report
   as closed, work whose link shows an open, draft or unobserved pull request.

Every link changes the task version. Linking after the task is closed keeps its
acceptance current only when the pull request is one the accepted work already
names: the reviewed candidate's pull request, a pull request that a run
submitted before acceptance or the accepted progress artifacts name, or the only
pull request in the repository of a submitted commit that named none. It needs
project edit permission. A pull request the accepted evidence does not name, a
link made through the generic external-link route and a task whose acceptance
has no submission evidence still make acceptance stale, and a task that depends
on it is held with `prerequisite_acceptance_required` until it is accepted
again. A new link carries no merge evidence until GitHub is read for it:
catch-up then keeps acceptance only when the observed head is the reviewed
commit, so a pull request with other code makes it stale. Link first, run
catch-up, and only then decide whether anything needs reopening.

### One pull request, several tasks

When one pull request delivers more than one task, link it to each of them,
including a task whose branch was merged into another task's branch. A link
changes the task version, so add it only while that task has no queued or running
assignment: a link during a run makes the worker's submit fail as a scope change.
Link each task after its worker has submitted and before you assign its review,
before the merge at the latest, and run catch-up for each task. A task with no link to the merged pull request has no merge for
WorkChord to verify, so it stays held for the merge and so does every task that
waits for it.

### Accept work without a pull request

Some tasks change no repository: a change to a running system, a data
correction, an analysis or a recorded decision. They are accepted on an
evidence record instead of a pull request.

1. **The submission says why there is no pull request.** It states the reason
   in `delivery_trace.none`. Work whose newest submission names no pull request
   is not held for a merge, so an accepting review closes it at once. A link
   on the task alone does not hold it. When the newest submission names a pull
   request after all, the accept waits for its merge: an agent reviewer's pass
   is kept as an approval, and a person's or operator's accept is kept as
   accepted, awaiting merge, as in [Wait for the merge before
   acceptance](#wait-for-the-merge-before-acceptance).
2. **The worker keeps an evidence record.** It maps each acceptance criterion to
   the result observed for it: what was checked, when, on which system, and what
   it showed. Redact it before anyone else reads it: no keys, tokens, passwords,
   personal data or raw logs. Name a secret or a record, never its value. Keep
   the record where the project's rule for internal records says, and name where
   it is in the submission's criterion progress and artifacts. Agent keys cannot
   post task comments, so the evidence never goes there.
3. **Reported results are marked.** A result that an operator, the owner or a
   peer reported, and the worker did not observe itself, is marked as reported,
   with who reported it and when. The reviewer decides whether a reported result
   is enough for its criterion.
4. **Residuals are listed.** The record names what was not done or not checked,
   what is left to watch, and who owns it. A residual that a criterion needs
   means the criterion is not met; the reviewer requests changes. Record any
   other residual as a linked Triage item or a follow-up task.
5. **An independent reviewer on a different model accepts it.** Route it like
   any other review: a reviewer who did not do or report the work, on a
   different model from the worker when the team has one, otherwise an
   independent reviewer session or a person. The reviewer checks each criterion
   against the evidence record, not against the worker's summary.
6. **Accept in dependency order.** When these tasks build on each other, such as
   a rehearsal before a live change, accept the prerequisite first, as in [Move
   tasks through their statuses](#move-tasks-through-their-statuses).

Before a task changes a live system, such as a production server, a shared
database or a running deployment, its brief requires four things, and the
evidence record shows each of them:

- **Rehearse.** Run the change on a copy or a test system first, and record the
  result.
- **Back up.** Take a backup that can be restored, and record where it is.
- **Record the rollback.** Write down the steps that undo the change, and the
  point after which they no longer work.
- **Get the owner's approval.** The owner approves the change before it starts.
  [Record an owner's approval](intake-planning-and-task-briefs.md#record-an-owners-approval)
  says when to record it.
  A workspace operator or the project's PM agent records that approval on the
  task with `POST /api/tasks/{task_id}/approvals` (MCP
  `agent_record_owner_approval`), on the owner's instruction: who approved, the
  day, the current `brief_revision` and `artifact_revision`, a note of what was
  approved, and the reason in `X-Command-Reason`. The record is advisory: it is
  not a review and accepts nothing. To hold the live change until the owner
  approves, make the rehearsal its own task with `owner_approval_gate` in its
  brief, make the live task wait for it, and record the approval on the
  rehearsal task. The live task's start is refused with
  `owner_approval_required` until then. On a server that does not list
  `recorded-owner-approvals-v1`, record the approval as a decision in a project
  update, with the approver and the date.

A reviewer requests changes when any of the four is missing from the record.

### Reopen a closed prerequisite whose acceptance is stale

A delivery hold with the reason `prerequisite_acceptance_required` on a closed
prerequisite means its acceptance no longer matches its current version. Read the
hold on the dependent task (`agent_list_delivery_dependencies`,
`GET /api/tasks/{task_id}/delivery-dependencies`, or `delivery_holds` on the
pipeline). Link and catch up first, as above: a late link of the accepted pull
request needs no reopen. When the hold still stands:

1. `PUT /api/tasks/{task_id}/status` cannot move a closed task and is refused.
   Follow `hold.command` exactly: send `hold.command.payload` to
   `POST /api/tasks/{task_id}/commands` (MCP `agent_apply_task_command` with
   `hold.command.mcp_arguments`). The payload is the task command `reopen` at the
   `expected_version` the hold was read at, with a `reason`. Read the hold again
   when the task's version has changed.
2. Reopening needs project manage permission: the project's manager role, and
   for an agent key also `planning:write` (or `admin`). It does not need
   `work:execute`, so the project's PM agent with the manager role sends the
   command itself. It clears the task's acceptance and returns it to `active`.
   Reopening also stops issued work that waits for the task: tell those workers
   first, as [When it cannot wait for a run](assignment-scheduling-and-delivery-control.md#changes-that-make-issued-work-stale) says.
   When the task is a subtask whose summary parent is closed, reopening it would
   also change the parent's derived status, and that is still refused to a PM
   agent: hand that case to a person or operator with project manage
   permission.
3. Resubmit the work, have the independent reviewer accept it again, and wait for
   the merge to count (see [Wait for the merge before
   acceptance](#wait-for-the-merge-before-acceptance)). A person who reopened
   already delivered work can resolve it with the `resolve_manual` task command.
4. Re-read the dependent task's delivery dependencies after each step until every
   edge shows `ready` `true`. A hold for a resolved prerequisite (its reviewer
   accepts it) or a canceled one (record a replacement) names its own next owner
   and carries no `command`; reopening does not clear them.

When a release ships, link the release to the code it shipped: its merge pull
request or its release tag
(`https://github.com/<owner>/<repo>/releases/tag/<tag>`), through
`workspace_create_release_github_link`. Re-read it with
`workspace_list_external_links` (`entity_type` `release`) and name the link in
the release's project update. A release without either link is not reported as
shipped.

## Close Out a Release

Shipping a release is a set of separately authorized stages, not one action. A
GitHub release publication and a recorded deployment each have their own record,
and neither is the other.

To close out a release with the portable iteration CLI, write a release plan and
run `workchord-iteration release --journal <release journal> --plan <plan>`. Each
stage (`cut`, `docs`, `tag`, `provider_release`, `deployment`, `cleanup`) needs its
own recorded decision, passed with `--decision` (repeatable). Docs, tag, provider
release and deployment decisions name the exact release commit, and a deployment
decision names its attempt number, starting at 1. The command reads back the
release, its required tasks, their merges and the final CI before the cut, then
stops at the first unauthorized stage with exit status 2; run it again with the
same journal and the next decision. `workchord-iteration release-status --journal
<release journal>` shows where it stopped, without network access. A failed
deployment leaves the release unshipped until a decision for the next attempt is
recorded. The command runs in the coordinator's process with the operator's
credential and an authenticated `gh`. A PM agent does not hold or request that
credential: prepare the plan, hand over the decisions that need an owner, and read
`release-status`.

Record each deployment on the release with `workspace_record_release_deployment`
and read them with `workspace_list_release_deployments`. See
[api-and-mcp.md](api-and-mcp.md#manage-releases-and-their-deployments).

### Close a release

Close a release in this order. The steps hold whether you run them by hand or
through the iteration CLI above.

1. **Decide every open Triage item** before you build the release candidate,
   early enough that a fix still fits before the target date. A critical one
   joins this release with the owner's approval. Read the list again right
   before the go or no-go for the cut, and give neither while an item is
   undecided. See [Decide open Triage items before a
   release](#decide-open-triage-items-before-a-release).
2. **Check each batch rendered before its merge.** Run the rendered check of an
   interface change on the batch, before its pull request merges, with the
   evidence named in the brief. A defect found then is fixed in that batch.
3. **Refresh generated documentation after each merge.** When the project keeps
   generated documentation, refresh it the project's own way after every merge
   into the base, not once at the end, so the final state needs no large
   refresh. The iteration command's `docs` stage then only confirms the
   documentation already refreshed this way; it is not a second refresh.
4. **Keep the final check a short confirmation.** After the last merge, confirm
   on the base that the release works as a whole: the main flows and the
   changes of this release. Plan it early enough that a fix still fits before
   the target date. It confirms; it does not replace the per-batch checks.
5. **Apply the blocking rule.** A regression that this release introduced
   blocks the cut, and so does every other critical item of step 1: fix it,
   merge the fix on the gate, and confirm again. Only the owner's recorded
   decision keeps a critical item that is no regression out of the release, and
   it then goes to the next bugfix release. Any other defect, such as an older
   one that is not critical, does not block the cut: file it as a Triage item
   with its evidence, as in [Run
   Triage](intake-planning-and-task-briefs.md#run-triage), decide it as in step
   1, and name it in the final project update.
6. **Have the release notes compared.** Before the tag and the publication, an
   independent reviewer on another model passes their final text against the
   exact range of the release, as in [Compare the release notes with the merged
   changes](#compare-the-release-notes-with-the-merged-changes). Publication
   waits for that pass.
7. **Cut from a green base.** Cut, tag and publish only from a base commit that
   has a completed, successful CI run for that exact SHA, as in [Gate every
   merge on the head's CI run](#gate-every-merge-on-the-heads-ci-run). The run
   of the last pull request's head does not replace it.
8. **Record the deployment and ship the release.** Record each deployment with
   `workspace_record_release_deployment`, and make sure the release reads as
   shipped: publishing the full GitHub release for its tag ships it when the
   repository is mapped to the project (see
   [api-and-mcp.md](api-and-mcp.md#manage-releases-and-their-deployments)).
   Read it back with `workspace_get_release`, and link the release to its tag
   or merge pull request with `workspace_create_release_github_link`.
9. **List what stays open.** Publish a final project update that lists what
   stays open with its owner: unaccepted tasks, filed defects, held approvals,
   follow-up tasks, and residuals from evidence records.
   When a forecast was given, include its [record against the observed
   times](assignment-scheduling-and-delivery-control.md#record-forecast-against-observed).

Closing tasks depend on each other only where one needs the other's result: the
cut needs the final confirmation, the second reading of Triage in step 1 and a
green base, the tag needs the cut and the passed release notes, a deployment
needs the tag, and the final update needs the deployment record. Filing defects,
refreshing documentation and drafting the notes and the update need none of
these, so run them in parallel.

### Decide open Triage items before a release

Open means `new`, `accepted` or `snoozed`. Read them with
`GET /api/triage?status=new&status=accepted&status=snoozed` (MCP
`workspace_list_triage_items` with `statuses`), page by page with `offset`
until a page is empty, and decide only then: each decision shifts the pages.
Without the statuses, a snoozed item that is not due stays out. With managed
sign-in the list holds only what your roles open: when `GET /api/auth/me` shows
you no role in the workspace, items without a project are missing and nothing
says so, so ask the owner to check those. Also ask the owner to move here any
fault of another project that breaks this release.

Give each item of the release's project, and each without a project, one
[recorded decision](intake-planning-and-task-briefs.md#choose-a-disposition),
the first of these that fits:

- **Duplicate:** mark it, with its one target. A critical fault is a duplicate
  only when the task or item that owns it is in this release or joins it, stays
  out by the owner's recorded decision, or has an accepted fix that this
  release already contains. First confirm that an accepted fix covers this
  report. Leave the request unlinked: a link [stops the target task's issued
  work](assignment-scheduling-and-delivery-control.md#changes-that-make-issued-work-stale),
  and with managed sign-in a key without a workspace role is refused it.
- **Critical**, however old and whatever its priority hint: a security or
  access fault, loss of data, a failed upgrade, a blocked main workflow, or a
  regression of this release. It joins this release. Ask the owner first,
  because the scope changes, then follow [Add urgent work during an active
  iteration](assignment-scheduling-and-delivery-control.md#add-urgent-work-during-an-active-iteration).
  When no iteration of the release runs, first [create or choose one, and staff
  it](team-capacity-and-calendar.md); a new row can [stop issued
  work](assignment-scheduling-and-delivery-control.md#changes-that-make-issued-work-stale).
  Its step 2 is here the conversion of the item
  (`workspace_convert_triage_to_task`): send all that the step names, `tags`
  and `priority` included, or the item's are copied, and as `depends_on` what
  the fix waits for. A new target date or committed date needs the owner's
  approval too.
- **Not to be done:** decline it with the reason.
- **Another fault:** make it a task of the next bugfix release. Convert it
  into that release's iteration or, while it has none, into the project
  backlog (`POST /api/triage/{id}/convert-to-backlog` with `project_id`; its
  MCP tool needs `triage:write`, which the standard PM scopes lack). Add the
  task with `PUT /api/releases/{release_id}`, sending that release's
  `task_ids` and the new one. When there is no such release, create it first
  (`POST /api/projects/{project_id}/releases`), without dates.
- **A request for new work:** accept it or snooze it, with its next step.
- **One you cannot decide:** ask the owner, with all such questions in one
  list.

When you read the list again, decide what arrived since. An item that you
snoozed until an answer is undecided. Give the owner the decisions in a [project
update](#publish-project-updates).

### Compare the release notes with the merged changes

People upgrade and integrate by the release notes. Check their claims against
what was merged, not against descriptions of it.

1. **Make the notes a task of the release, for a worker,** so its run records who
   wrote them and on which model. The brief names the range as two full commit
   IDs, from the commit of the previous published release to the exact commit of
   this one, and takes steps 2 to 4 as acceptance criteria. In a release plan
   for the iteration CLI, list the task under `closeout_tasks`, so that the cut
   does not wait for it.
2. **The author traces every material claim to a change.** A material claim says
   what changed, what someone has to do, or what stays the same; an
   introduction, a heading or a line that leads into a list can make one. The
   claim matrix quotes it and names the merged change, what the author read or
   tried there, and the basis: `change`, or `summary`, `title` or `report` when
   the claim rests only on a description, such as a pull request text, a task
   title or somebody's account. Only `change` supports a claim. A claim of
   completeness or absence ("every", "same", "only", "never", "no migration")
   has to hold for everything it names: check the whole range for what changed,
   and the released code, also where the range did not touch it, for what it says
   now holds. What neither reading nor trying settles is unsupported.
3. **The author traces every change back to the notes.** Go through the
   difference between the two commits, not the titles or the tasks of the
   release, and compare with the previous release; generated files need no row of
   their own. Each behavior that a user, an operator or an integration notices
   has a row with its sentence, or with the reason why it has none, such as a
   repair of something that never shipped. One merge can hold several. A sentence
   that names only the area or a new version number does not say what behaves
   differently. The notes keep apart, where a reader finds each, what an operator
   has to do, what a client or integration notices, and fixes.
4. **Settle the text.** Correct or remove unsupported text; do not soften it.
   Record the SHA-256 digest of the text exactly as it will be published, with
   line-feed line endings. When publishing changes the file, for example by
   dropping its title or rewriting links, digest the result. Submit that text,
   the digest, both commit IDs and the matrix. The matrix is an internal evidence
   record, redacted as in [Accept work without a pull
   request](#accept-work-without-a-pull-request); nothing from it goes into the
   published notes.
5. **Route the review to another model.** The reviewer's model differs from the
   model of every run that wrote or changed the notes (`resolved_model_id`, or
   `model`). Another client, session or effort setting of the same model is not
   another model. When a model is not recorded, or no other one is available, a
   person who did not contribute reviews, or publication waits. The reviewer
   gets the text, the range and the matrix, and checks against the changes
   themselves.
6. **Read the verdict on the notes task.** That review is the one record of the
   comparison. `GET /api/tasks/{task_id}/timeline` shows
   `agent.verification_verdict`, or `agent.verification_approval` for a pass held
   for a merge, with the `observed_model` and the `evidence`. Confirm that the
   model is another one than the author's, and that the evidence names your
   digest and both commits. A person who reviews names them in the review's
   `reason`. In a [coordinator
   run](system-map-and-authority.md#run-as-a-coordinator) without agent keys,
   both models are there too.
7. **Publish only what the pass covers.** Right before the tag, and again before
   the publication, compute the digest and read what the release commit gained
   since the compared commit. A changed text, or a later change of behavior, such
   as code, a setting, a default, a migration or a dependency, reopens the
   comparison for what changed: the author updates those rows, and the reviewer
   passes the new digest and range. A commit that changes no behavior, such as
   one that only adds the notes, does not. Reopen an accepted notes task with the
   [`reopen` command](#reopen-a-closed-prerequisite-whose-acceptance-is-stale).
   The iteration command does not judge the notes: give its `tag` and
   `provider_release` decisions only after the pass.

## Move Tasks Through Their Statuses

A task moves `planned`, `active`, `resolved`, `closed`, and an agent never
writes those statuses through the REST status route: it is refused with
`agent_protocol_required`, and an agent that is not the verifier is refused a
close with `independent_review_required`. The worker's submit resolves the task.
A person starts and resolves manual work with the manual-execution commands.
A pass verdict moves `resolved` to `closed` in one step when the work has no
pull request or WorkChord has verified its merge; otherwise the pass is kept as an
approval, the task stays `resolved`, and the reviewer closes it after the merge
(see [Wait for the merge before acceptance](#wait-for-the-merge-before-acceptance)).
Owner acceptance closes it too. A plain status close (`PUT /api/tasks/{task_id}/status`
with `closed`) is refused, and the refusal names `POST /api/tasks/{task_id}/review`.
Close only through a review: a person's Review action (`POST /api/tasks/{task_id}/review`),
owner acceptance, or the assigned reviewer's verdict. A status close that carries
`brief_revision`, `artifact_revision`, `reason` and `evidence` is the same
accepting review; sending only some of them is refused. Batch updates, bulk status
changes and GitHub automation rules cannot close a task. In supervised mode the
person or coordinator who closes work uses `POST /api/tasks/{task_id}/review`,
never a status change. Closed is still not the same as accepted: the release's
accepted count requires a current independent verdict.

A dependent task cannot be accepted while a prerequisite is still open
(`prerequisites_not_closed`). A dependent and its prerequisite can be accepted
in one command, in either order: the closed-prerequisite check runs when the
command finishes, against its final state. So the order only matters when you
accept them one at a time.

When you accept a batch of tasks separately, accept them in dependency order:
the prerequisite at the bottom of the chain first, then each task that builds on
it. A `409` with `prerequisites_not_closed` names the blocking task. Accept that
task, then read the dependent again. Never retry the refused call unchanged.

### Record acceptance on closed work

Use the `/acceptance` row in [Choose a human or operator review
route](#choose-a-human-or-operator-review-route) to record the earlier decision
on each eligible task. Check the `closed_acceptance_recorded` timeline event
and the current review against the supplied reason, evidence and revisions.

A task whose prerequisites are still open cannot start, so work begun early on
an unmerged branch stays `planned` until they are resolved or, for delivery prerequisites,
accepted. After a merge, run GitHub catch-up and check the WorkChord review for
the submitted revision. If the task is awaiting review, confirm its verification
owner. If the reviewer holds a merge approval, report that WorkChord recorded the
merge so the reviewer can close it. If the reviewer requested changes, follow the
rework assignment. Do not report the task accepted until it is closed from a
current independent pass.

## Gate Every Merge on the Head's CI Run

A pull request is green only when it has a completed, successful CI run for its
exact head commit. A pull request that shows no failing checks is not green: the
run can start minutes after the push, so an empty or pending list means no
verdict yet. Read the head SHA of the pull request, find the run for that SHA,
and wait until it has completed successfully. A push after the run replaces the
head and starts the gate again.

- Re-read the pull request's review threads immediately before you merge, not
  when you last looked. Every thread needs a fix or a reasoned reply and must be
  resolved. A thread opened after your last read blocks the merge until it is
  answered.
- When the project configures automated reviewers on its pull requests, they
  start only after the pull request is marked ready for review, and they can
  take minutes. After you mark it ready, wait until each configured automated
  reviewer has posted a review or a decline for the current head, then read the
  threads. A push replaces the head and starts the wait again. A decline, such
  as a reviewer that has no quota left, is written in the merge note
  (see [Check the base before you merge](#check-the-base-before-you-merge)) with
  the reviewer's name and the head it declined; it never replaces the
  independent review.
- Do not delete the head branch until its CI run has finished; the run is the
  evidence that the merged head was green.
- Report a merge that happened before the run existed as a gap, and do not
  describe it as green.

### Classify a failed check before a rerun

Read the log before anyone reruns anything. The class follows from the stage that
failed, its exit result and what the log says, not from the name of the check: a
check that is named after tests can fail while it installs packages.

**Record the failure first.** A later green run does not erase it. Before any
rerun, put this record where others can open it, in a comment on the pull request
when there is one:

```text
Failed check: <check>, <URL of this attempt>, for <head>
Stage and result: <stage>; <exit code, or the result word as the host or runner wrote it>
First error: <the first error line, without secrets>
Class: <class>; owner: <who>; next action: <what>
Rerun: none, or <what was rerun>, <why>, <URL>, <outcome>
```

**Then classify.**

| Class | It fits when | Rerun | Owner |
| --- | --- | --- | --- |
| **Setup or infrastructure** | The failed stage only prepares or hosts the check: fetching, installing, starting a service, a lost machine, a full disk, a refused or rate-limited call | Useful when the cause is outside the change and has passed or was removed. A cause that returns each time, or that the change made, needs a fix first | You, or whoever operates the CI environment; the worker when the change made the cause |
| **Exhausted time** | A time limit ended the stage, and no error came before it | Useful only when work moved on until the limit and nothing in the change explains the extra time. No progress in one step or test is a possible hang: investigate it as a defect. A higher limit is a change that needs review | You; the worker for a hang or a slower change |
| **Suspected flaky** | The check ran, and evidence shows that the same head can give both results: both are on record, or the log shows a dependence on time, chance, concurrency or an outside service that the test does not control. That the failure looks unrelated to the change is not evidence | Once, after the record and a Triage item | You |
| **Defect** | The check ran and found something wrong, such as a failed assertion or a compile, type or lint error. A failed assertion stays here until an investigation shows the evidence of the row above | Not before an investigation. A test that fails only in a certain order is reproducible, so it is a defect of the test or of the code, even when it passes alone | The worker |
| **Unclassified** | No other row fits, or you cannot tell: the log is missing or cut off, or you do not know the output or the result word | Not as if it were flaky. First get the missing evidence, such as the full log, or what the word means from whoever operates the runner. When only a new run can give it, rerun once and record that purpose | You, with the next action named |

A canceled or superseded run is neither a pass nor a failure and gets no class.
Find out what stopped it. After a newer head, gate that head. A time limit, which
some hosts report as canceled, is exhausted time. Otherwise start the run again
and record why.

**Rerun selectively.** Rerun only the failed jobs, for the same head; when the
host cannot do that, rerun the whole run and say so. Add the outcome to the
record. When the same failure returns, stop: do not rerun it again before you have
classified it anew. A rerun never replaces a [base refresh](#check-the-base-before-you-merge).

**Track and escalate.** For a suspected flaky or unclassified failure, file a
[Triage item](#triage-discoveries) with the check or test, the URL of the failed
run, the head, the first error and the reproduction: what was tried and what
happened, or who tries next. Keep it when the rerun is green. A second occurrence
is the same test or step failing with the same first error again: on the rerun, on
a later head, on the base or on another pull request, however long after. An
earlier failure that a rerun turned green is the first occurrence, even when
nobody filed it, so search Triage and the earlier attempts of the runs. At the
second occurrence, stop rerunning, add both run URLs to the item, tell the project
owner and plan the investigation or the fix as work. A worker or reviewer who
meets the failure reports it to you.

**The gate stays.** A green rerun shows that this head can pass, not that the
first failure was harmless. Merge only when every check that the code host or the
project requires has succeeded for the exact head in a completed run; the [base
check](#check-the-base-before-you-merge) says what never counts. Only a reviewed
change may skip, quarantine or remove a check, and only the owner stops requiring
one.

**WorkChord does not classify.** The `checks` of the [reconciliation
view](#read-the-github-reconciliation) hold one state for the observed head:
`failure` also covers a canceled or timed-out check, `success` also covers a
skipped one, and no check name, log, run link or earlier attempt is kept. For an
open pull request with a `failure`, its `next_action` can send the worker to fix
the checks, whatever happened. Read the run on the code host and classify it
yourself.

#### Worked example: one head, two log forms

The checks of head `h1` run on two runners. One writes lines of text, the other
writes records. The PM records each failure before the next action.

| What the log shows | Class | Next action and owner |
| --- | --- | --- |
| `could not resolve host` while packages install, exit code 1, no test ran. The other form: `{"stage":"prepare","result":"error","detail":"connection reset"}` | Setup or infrastructure | PM: rerun that job when the service answers |
| `export-total: expected 3, got 2`, exit code 1. The other form: `{"stage":"test","result":"failed","case":"export-total","expected":3,"actual":2}` | Defect | Worker: investigate; no rerun |
| `report-list: expected 0 rows, got 1`. It passes alone and fails each time it runs after `report-create` | Defect that the order reproduces | Worker: fix the test or the code that leaves the row |
| Tests still finish one by one when `time limit exceeded` ends the job | Exhausted time | PM: compare with the usual duration and the change, then rerun if the change does not explain it |
| `{"stage":"test","result":"timeout"}`, with no output since `sync-retry` started, far beyond its usual duration | Defect: a possible hang | Worker: investigate |
| `{"result":"E7"}` and no log | Unclassified | PM: ask the operator of the runner what `E7` means and for the log |
| `upload-retry: connection closed`, and the test does not wait until its server listens | Suspected flaky | PM: record, file Triage, rerun once |

`upload-retry` passes on the rerun, and every required check is green for `h1`, so
this failure no longer holds the merge. Its record and Triage item stay. Nine days
later it fails the same way on another pull request. That is the second
occurrence: the PM does not rerun it, tells the owner with both run URLs and plans
the fix.

### Check the base before you merge

A green run covers only the code it tested. The base can move after it, and two
changes that are each green can fail together without any merge conflict. Fetch
immediately before each merge and make three comparisons:

| Compare the pull request head with | Merge only when |
| --- | --- |
| The reviewed range | Every commit the pull request adds is covered for this exact head, as in [Decide what later commits need](#decide-what-later-commits-need). |
| Its CI run | The newest run for this exact head has completed successfully. |
| The current base head | The head contains it, or nothing the base gained since the merge base overlaps the pull request. |

```text
git merge-base <base> <head>                the base commit that the head contains
git diff --name-only <merge-base> <base>    what the base gained since then
git diff --name-only <merge-base> <head>    what the pull request changes
```

What the base gained overlaps the pull request when it affects any of these:

- a path that the pull request also changes;
- a shared registry that the pull request adds to or reads, such as a
  catalogue, a settings schema, a translation file or a migration chain;
- an input of a generated file that the pull request also feeds or regenerates;
- a file that the pull request uses without changing it: code it calls, a
  setting it needs, or output that its tests read.

The two file lists show only the first kind. Read the base's changes for the
others, and treat a case you cannot decide as an overlap.

1. **No overlap: merge.** The run and the review still stand, and the branch
   needs no refresh. Only the last pull request of a release always contains the
   current base (see [Several batches in one
   release](#several-batches-in-one-release)).
2. **Overlap: refresh first.** Have a worker or the coordinator merge the
   current base into the branch, regenerate generated files, and fix what the
   combination breaks. Never rebase reviewed commits. The new head needs its
   own successful CI run and the review that [Decide what later commits
   need](#decide-what-later-commits-need) names. Refresh before the final
   submission when you can; a task that is already Implemented and whose
   submission names the pull request has to [come back
   first](#send-an-implemented-task-back-for-a-new-head).
3. **Overlapping pull requests: one at a time.** After you merge the first,
   wait until the base's own CI run for the resulting commit has completed
   successfully. When a later merge canceled that run, wait for the run of a
   later base commit instead. Then refresh the next pull request from that
   commit and gate it again. When the base run fails, repair the base first.
   When the project runs no CI on its base, the refreshed head's run is the
   integrated result. A stacked pull request that already contains the first
   one's final head was tested with it and does not wait.

A canceled, superseded or unfinished run never counts, and neither does a run
that skipped a required check or a success for an earlier head. A rerun can
repeat the old combination, so it does not replace a refresh. Read the run
itself: `checks` in the GitHub reconciliation names no base revision and does
not treat a skipped check as a failure. When the base moves again before you
merge, compare again.

**Leave evidence that others can read.** The worker, the reviewer and the host
that integrates can work in separate directories and sessions. Put this record
in the merge note, with full commit IDs that are pushed and links that everyone
on the project can open. A local path, a local log or an unpushed commit is not
evidence. The merge note is a comment on the pull request, written immediately
before the merge. A second comment adds the line `After the merge` when that run
has completed. A merge commit message cannot take that line, so it never
replaces the comment.

```text
Base checked: <base head>; the head contains <merge base>
Reviewed: <base>..<head> for each task, by <reviewer>
Combined head: <head>, confirmed by <reviewer>
CI: <run URL>, completed, success, for <head>
Required checks: <each name>, success, for <head>
Failed attempts: none, or <links to their records>
Overlap: none, or <what overlapped>, refreshed in <merge commit>
After the merge: <base commit>, <run URL>, <result>
```

The reviewer records its confirmation of the combined head in its verdict. When
no verdict carries it, for example because no integration task exists and the
verdicts name only the separate ranges, quote the reviewer's report in the note
with its model and date. Commits that followed a verdict add the lines of
[Record the decision](#record-the-decision).

### Decide what later commits need

A verdict covers one head: the commit the reviewer reviewed. This section alone
defines when a later commit, or a changed decision, needs another verdict. The
reviewer's own reference lists what it rechecks in each case.

List the commits after the reviewed head (`git log <old-head>..<new-head>`) and
the files they change. Classify by what a commit does, not by who asked for it
or how small it is: a correction that a review, a failed CI run or an automated
reviewer caused is judged like any other. When several rows fit a commit, or you
cannot decide, take the first that fits. A changed decision adds its own row to
what the commits need.

| What followed the verdict | What it needs |
| --- | --- |
| **Behavior change,** or any other commit that no row below describes: code, a setting, an interface, data, generated output, documentation | Independent review of the affected range on the new head: the later commits and everything that relies on what they change |
| **Conflict resolution:** a merge in which someone decided a conflict, or a base integration that overlaps the pull request although it merged without a conflict (see [Check the base before you merge](#check-the-base-before-you-merge)) | Independent review of the merge and of the affected range on the new head |
| **Narrow test-only correction:** only test files change, every test still checks the same thing (no assertion, expected value, skip or selection changes, no fixture, mock or test data weakens a check, and no test is removed), and it does not answer a Request changes | Independent review, or a [PM comparison](#compare-the-heads-yourself-only-where-policy-permits) where permitted |
| **Clean base integration:** a merge of the current base without a conflict, without an overlap and without any other change | Independent review, or a [PM comparison](#compare-the-heads-yourself-only-where-policy-permits) where permitted |
| **Changed decision:** the brief, a criterion, the scope or a fact that the verdict relied on changed, with or without a commit | The task back from review, an updated brief, and a new verdict against the changed criteria |
| **Only the client, the account, the session or the model changed** | No new verdict. The verdict stays with the reviewer who gave it and with its head; it passes to nobody else. What a new contributor commits is a later commit in one of the rows above, and the reviewer has to be independent of that contributor too. A new reviewer reviews the work and gives its own verdict |

Whether the submission names the pull request decides the route:

- **It names the pull request.** Every new head needs a new submission and a new
  verdict, in every row. WorkChord binds a held approval to the submitted commit
  and counts only a merge of that commit. A push alone leaves the approval
  `pending`, and the merge is then held as `stale_head`. A new submission makes
  the approval `stale`.
- **It names a commit range without a pull request,** as in a [serial
  lane](#serial-lane). The later commits are a new range of the task they belong
  to, and a merge of the base belongs to none. Send the reviewer the old head,
  the new head and the row, or compare the heads where that is permitted.

A changed task can make a held approval `stale` even when no commit follows, so
read the approval's `state` after every change. When it is `stale`:

- A changed title, project or dependency, or a change that gives the brief a new
  revision, also clears the worker's progress. [Send the task
  back](#send-an-implemented-task-back-for-a-new-head) for new progress, even when
  its commits stay the same.
- A change that keeps the progress needs no new submission. Examples are another
  priority, another assignee, and a brief in which only `routing` or
  `owner_approval_gate` changed, because that keeps the brief revision. Refresh
  the review assignment: cancel it and create it again, because an update leaves
  it stale. The reviewer then gives its pass again for the same head.

#### Compare the heads yourself only where policy permits

A PM comparison replaces the reviewer's recheck only for the two rows that name
it, and only when all of these hold:

1. No task that the pull request delivers has a submission that names it, so no
   held approval and no merge check is bound to an earlier head.
2. The project does not set `require_different_review_publisher`, and no rule of
   the owner, the project or the brief asks for a review of every commit. When
   you have not read the policy, a comparison is not permitted.
3. You made none of the commits that you compare.
4. You read the whole difference between the old and the new head, and it holds
   nothing outside the row. For a test-only correction, that includes changed
   fixtures, mocks and test data: they can weaken a test without touching an
   assertion. For a base integration, `git show --remerge-diff <merge-commit>` is
   empty, and you read what the base gained for an overlap, because an empty
   result does not show that nothing overlaps.

A comparison is your decision, not a verdict, and it closes nothing. It never
replaces a completed, successful CI run for the new head, an approval that the
code host, the project or the owner requires (including one that the host
dismissed after the push), a hold on a protected merge, or the wait for
automated reviewers. When one condition fails, send the range to the reviewer.

#### Send an Implemented task back for a new head

A worker can submit only a task that is Active. You decide that the new head is
needed; the reviewer returns the task:

1. Tell the assigned reviewer what the new head needs, such as a refresh from a
   named base commit, a fix or a changed criterion, and which worker takes it.
   Do this before anyone pushes. A push that WorkChord observed makes the review
   assignment stale; treat every edit that is not on the
   [safe list](assignment-scheduling-and-delivery-control.md#changes-that-make-issued-work-stale)
   the same way, and refresh a stale assignment first.
2. The reviewer records Request changes with that as the minimum change. A pass
   that is still held does not prevent it, and the task becomes Active as rework.
   Where a person reviews, that person requests changes. On a project with a
   strict publisher policy you can return released work yourself with
   `return_for_evidence`, as in [Handle model evidence and
   escalation](#handle-model-evidence-and-escalation).
3. Change the brief only now, when the decision changed (for other issued work,
   see [Changes that make issued work stale](assignment-scheduling-and-delivery-control.md#changes-that-make-issued-work-stale)). That makes the queued
   rework assignment stale: cancel it and create it again for the same worker,
   with `purpose` `execution` and `queue_class` `rework`. When the brief got a new
   revision before the return, no submission belongs to that revision. The receipt
   then holds the rework with `rework_submission_owner_unavailable`, and you create
   the assignment in the same way.
4. The worker submits the new head, and the reviewer gives a new verdict on it.

This Request changes counts like any other rejection, and the second one makes a
decision due, as in [Decide before another round](#decide-before-another-round). So
bring the branch up to date before the submission when you can.

#### Record the decision

Add these lines to the merge note for each step from one head to the next,
whether the reviewer rechecked it or you compared it:

```text
Later commits: <old head>..<new head>, <row of the table>
Changed files: <every path>, or for a base integration <merge base>..<base commit>
Decided by: <reviewer, with its verdict> or <PM, comparison>, <date>
Permitted by: <why no submission is bound to the old head>, <the policy that was read>
Remaining risks: <what the check did not show>, or none known
```

`Permitted by` is only for a comparison. See [Worked example: commits after the
verdict](#worked-example-commits-after-the-verdict).

### Stacked pull requests

Stack pull requests only when each branch contains its predecessor's final head.
Merge them in order, bottom first, with merge commits. A completed green run
stays valid while the pull request's head is unchanged and the pull request is
mergeable, so the pull request behind a merged one needs no new run unless its
head changed or the base gained an overlapping change from outside the stack (see
[Check the base before you merge](#check-the-base-before-you-merge)). Put a fix
in the earliest pull request that owns the file, then update the pull requests
behind it so each still contains its predecessor's final head. Each of them then
has a new head, and its predecessor counts as its base in [Decide what later
commits need](#decide-what-later-commits-need). Say in each description what it
is stacked on, so a reviewer does not read the predecessor's changes as out of
scope.

## Merge Pull Requests That Share Regenerated Files

When the project keeps generated files in the repository, pull requests that
regenerate shared files (generated documentation, contract fixtures) conflict
with each other: every merge makes the remaining ones
conflict, and a conflicting pull request gets no CI on GitHub. Merge them one at a time,
or stacked so each one is prepared on top of the one below it and merges bottom
first. Ask the worker to regenerate the shared files before opening the pull
request, so CI runs once instead of after every rebase. The stacked merge queue example in the WorkChord repository,
`examples/integrations/stacked-merge-queue`, does this and reports tasks that
did not close; it never writes task statuses.

Put a small follow-up change into the next queued pull request instead of
opening a new one; a new one joins the queue and conflicts again.

## Deliver Several Tasks as One Batch

Batch tasks that belong together, such as the subtasks of one parent or tasks
that change the same files, when separate pull requests would conflict with
each other or wait for CI one after another. Leave out a task whose review is
still open, and a task risky enough that you may have to drop it.

A batch takes one of two shapes. Both end in one pull request with the same
merge gate.

- **Integration shape.** Each member is implemented and reviewed on its own
  branch from the same base, and an integration task merges the members into
  one batch branch. Choose it when the members are independent of one another
  and can be worked on in parallel.
- **Serial lane.** The parent has one worktree and one batch branch, and its
  subtasks are committed on that branch one after another, each reviewed as
  its own commit range. Choose it when the subtasks depend on one another or
  change the same files, so that parallel branches would conflict.

### Combine the work before the final review

This holds for every shape, and also when tasks built in parallel end up in one
pull request without an integration task. A pass for each task alone does not
show that they work together, or with the current base.

Combine first when work built in parallel meets in the pull request, or when
the base has moved in files the pull request uses, as in [Check the base before
you merge](#check-the-base-before-you-merge). You own this step; have a worker
or the coordinator carry it out when you do not work in the repository.

1. **Put everything on one head.** Bring the final commits of every task onto
   the pull request's branch and merge the current base into it.
2. **Run the full tests on that head.** Run the project's whole test suite, not
   only the tests selected for one task. A completed, successful CI run for
   that exact head counts when it runs the whole suite. When CI runs only part
   of it, run the rest too and share that result with the commit ID.
3. **Send a failure to its owner.** A failure that appears only in the
   combination is real, even when every task passed alone. Fix it in a new
   commit: under the integration task when there is one, otherwise under the
   task whose assumption no longer holds. Have that commit reviewed, and repeat
   from step 1.
4. **Ask for the final review last.** Give the reviewer the combined head, the
   base revision it contains, each task's range and the CI run. The reviewer
   confirms that head, not only the separate ranges. For a later push, see
   [Decide what later commits need](#decide-what-later-commits-need).

See [Worked example: green alone, red
together](#worked-example-green-alone-red-together).

### Integration shape

1. **Review the members first.** Each member task is implemented on its own
   branch from the same base and passes its independent review before it joins
   the batch. That pass is not acceptance. A member submitted as a commit range
   is held by its reviewer until the batch merges, as in step 7 of the [serial
   lane](#serial-lane). A submission that names the batch pull request has to
   name its final head (see [Decide what later commits
   need](#decide-what-later-commits-need)).
2. **Hand out shared numbers.** When members add entries to a shared ordered
   sequence, such as database migrations, give each worker its number in member
   order when it asks, so the chain is already close to linear. Take the
   numbers from those you handed out at planning for the whole release (see
   [Several batches in one release](#several-batches-in-one-release)).
3. **Order the members.** Put prerequisites first, and a member that others
   build on before them. Keep the order of the chain entries you handed out.
4. **Assign the integration as a task.** It is a worker task, not a new role:
   name the base, the batch branch, the members in order, and where their
   descriptions are. The worker follows the worker skill's integration
   reference, which resolves conflicts by kind of file, resets any generated
   directories to the base exactly, verifies the combined result with the full
   tests, and splits a description longer than the host's limit (GitHub: 65,536
   characters) into comments.
5. **Review the merge resolution.** Route the batch to an independent reviewer,
   on a different model from the ones that implemented and integrated it when
   the team has one, otherwise an independent reviewer session or a person. A
   reviewer on the same model tends to share their blind spots: a fix that
   defers a check can also delay a read-only probe that must answer
   immediately, and a reviewer reasoning the same way accepts it.
6. **Merge on the gate.** Merge only when the batch head has a completed,
   successful CI run for that exact SHA, as in [Gate every merge on the head's
   CI run](#gate-every-merge-on-the-heads-ci-run), the [base
   check](#check-the-base-before-you-merge) passed, that head is covered as in
   [Decide what later commits need](#decide-what-later-commits-need), each
   configured automated reviewer has posted a review or a decline for that head,
   and you re-read the review threads after that, immediately before the merge.
   Write a decline in the merge note; it never replaces the independent review.
7. **Merge one at a time when generated files conflict.** When the project
   keeps generated files in the repository and open pull requests share them,
   merge one, then bring each remaining one up to date with the base, reset its
   generated files to the base, regenerate them with the project's own tool, and
   wait for its new CI run and the confirmation of its new head before you merge
   it. Without shared generated files, only the merge gate with its base check
   applies.
8. **Close by review.** Link the merged pull request to every member task, as
   in [One pull request, several tasks](#one-pull-request-several-tasks), run
   GitHub catch-up, and let each task's reviewer close it from its approval or
   record the verdict it held. Never close a member with a status change.
9. **Delete only listed branches.** Write down the member and batch branches
   you will delete, confirm each one is merged into the base and its head's CI
   run has finished, and delete exactly those. Never delete branches by pattern
   or by age.

### Serial lane

1. **One worktree and one branch.** Create one worktree and one batch branch
   for the parent from the base. Name the base and the batch branch in every
   subtask's brief. Subtasks get no branches of their own. The subtasks
   take turns in the worktree. Hand it over, and give out everything else they use,
   as in [Give each lane its own
   resources](assignment-scheduling-and-delivery-control.md#give-each-lane-its-own-resources).
   A worker on another machine uses its own worktree of the batch branch.
2. **Work in dependency order.** Record the order as dependencies between the
   subtasks, and start a subtask only after the one before it is committed.
   Only one subtask is worked on at a time.
3. **Brief the next subtask from the previous head.** When a subtask is
   delivered, give the next worker the batch branch and the exact commit it
   starts from: the last commit of the previous subtask. Name the subtasks
   already on the branch, so the worker does not take their changes for its
   own scope.
4. **One commit range per subtask.** Each subtask is one or more commits, and
   every commit ends with the trailer `WorkChord-Task: WC-<task-id>`. The
   worker reports the base (the commit it started from) and the head of its
   range. The worker's submit carries the range: `base_commit_url` and
   `commit_url` together, with every commit in `commit_urls`. Only such a
   submission gives an agent reviewer a candidate to review; links alone do
   not. In a coordinator run, where the worker does not submit, record each
   commit on the subtask with `workspace_create_task_github_link` as the
   delivery record.
5. **Review each range.** Route each subtask to an independent reviewer with
   its base and head. Choose the reviewer against the range's actual
   contributors, as in [Route models across a batch](#route-models-across-a-batch).
   The reviewer reviews exactly that range and records the
   reviewed head. Its pass is held until the batch merges, as in step 7.
6. **Fix an earlier subtask with a follow-up commit.** Never rebase, amend or
   rewrite commits that were already reviewed. Add a follow-up commit on top of
   the batch branch with the earlier subtask's trailer, report it as a new range
   for that subtask, and handle it as in [Decide what later commits
   need](#decide-what-later-commits-need). When the follow-up changes files of a
   later subtask, that subtask's range is part of the affected range.
7. **Hold every approval until the batch merges.** No subtask is accepted
   before the batch pull request is merged. A subtask's submission names its
   commit range, not a pull request, and a submission without a pull request is
   not held for a merge: an accepting review would close the subtask at once.
   So each reviewer reports its verdict for the range to you and holds it.
   After the merge, link the merged pull request to every subtask and run
   GitHub catch-up, as in step 8 of the integration shape, then tell each
   reviewer to record its verdict.
8. **No integration step and no shared numbers inside the batch.** The branch
   is already one line of commits, so there is no integration task. A subtask
   that adds a migration builds on the one before it on the same branch;
   numbers are still handed out across the batches of a release, as below.
9. **Open one pull request and merge on the serial gate.** List each subtask
   in the pull request description with its commit range. When the base has moved
   in files the batch uses, merge it into the batch branch, as in [Combine the
   work before the final review](#combine-the-work-before-the-final-review).
   That merge commit belongs to no subtask's range; without one, there is no
   merge resolution to review. Merge only when every subtask's range has a passed
   independent review, the batch head is the head of the last reviewed range or
   every commit after it is covered as in [Decide what later commits
   need](#decide-what-later-commits-need), the [base
   check](#check-the-base-before-you-merge) passed, CI has completed
   successfully for that exact head, as in [Gate every merge on the head's CI
   run](#gate-every-merge-on-the-heads-ci-run), and you re-read the threads
   after the automated reviewers posted or declined.
10. **Close and clean up.** Follow steps 7 to 9 of the [integration
    shape](#integration-shape): one merge at a time when generated files
    conflict, closing each subtask by review with the pull request linked to
    it, and deleting only listed branches.

### Several batches in one release

When you cut one release into several batches, plan how they meet on the base
branch before any work starts.

1. **Merge each batch as soon as it is ready.** Merge a batch as soon as it has
   a completed, successful CI run for its head and a passing independent
   review, as in [Gate every merge on the head's CI
   run](#gate-every-merge-on-the-heads-ci-run). Do not collect green pull
   requests to merge together later: each merge moves the base, and pull
   requests left waiting conflict in shared files and need a new CI run. A batch
   that overlaps the one just merged is not ready yet: it waits for the
   integrated result and a refresh, as in [Check the base before you
   merge](#check-the-base-before-you-merge). A batch that does not overlap goes
   ahead.
2. **Name the shared hand-edited files when you cut the batches.** List the
   files that several batches would edit by hand, such as error or refusal
   catalogues and their tests, translation resources, lists of files that CI
   copies or checks, and migration chains. For each one, either keep all its
   edits in one batch, or order the batches that touch it, so the later batch
   starts from the base after the earlier one merged. Write that order into the
   briefs as dependencies.
3. **Hand out migration numbers across batches.** Give every migration of the
   release its number when you plan it, across all batches, not only among the
   members of one batch (see [Write the complete task
   brief](intake-planning-and-task-briefs.md#write-the-complete-task-brief)).
4. **Test the final candidate on its exact base.** Before the last pull request
   of the release merges, its head contains the current base head, with or
   without an overlap, and that head has a completed, successful CI run. After
   the merge, the resulting base commit needs its own run before the cut, as in
   [Close a release](#close-a-release).

### Route models across a batch

A batch has no model of its own. Each task keeps its own first choice,
escalation ladder and reviewer in `brief.routing`, and a subtask inherits none
of them from its parent. [Separate the actor, runtime, model and
publisher](system-map-and-authority.md#separate-the-actor-runtime-model-and-publisher)
defines the terms.

1. **Group by compatible first choice.** Read each task's `first_rung` and any
   [saved model choice](assignment-scheduling-and-delivery-control.md#check-quota-cost-and-model-choice-before-assigning).
   One worker can take consecutive tasks when its actor and binding match the
   first choice of each task and meet that task's required skills, tools and
   data policy. Dependencies set the order; group only within an order they
   allow. Each task still gets its own assignment and run or, in a coordinator
   run, its own record.
2. **Change workers where the first choice changes.** In a serial lane, hand
   the next worker the batch branch and the exact head. In the integration
   shape, each member has its own worker. Mixed first choices need neither a
   common model nor a separate batch.
3. **Decide a change of model openly.** Accept an observed reason, such as a
   quota hold, an unavailable runtime, a missing tool, or a decision for another
   model after repeated rejections, as in [Decide before another
   round](#decide-before-another-round). Keeping one working context is not a
   reason by itself. Decide before the attempt starts, and get the owner's
   approval where the owner or the project fixed the model, actor or reviewer.
   Record the planned choice, the new choice, the reason and who decided.
   - For work dispatched through WorkChord, update the task's assignee and
     routing, read `routing_check`, and dispatch again. Begin refuses a reported
     model that differs from the bound model's configured alias. A changed assignee
     or `first_rung` clears the saved model choice, so check what is left before
     you dispatch.
   - In a coordinator run whose workers hold no agent keys, leave
     `brief.routing` as the plan and record the actual model and the reason
     beside it.
   - Never edit the routing afterwards to match what ran.
4. **Record what ran for each task.** Planned routing never proves execution:

   | Evidence | Shows | Does not show |
   | --- | --- | --- |
   | `brief.routing` | The planned first choice, ladder and reviewer | Who or what ran |
   | The saved model choice and the assignment's binding | The actor and binding the PM selected | That this model ran |
   | The run's `configured_model_alias`, `resolved_model_id`, `model_trust_state` and declared harness session | The bound model, and the model and session the worker reported | Independent attestation |
   | The worker's report in a coordinator run | The model and client the worker reported | Independent attestation |

   Leave a model that nobody observed as unknown.
5. **Choose the reviewer against the actual contributors.** After submission,
   list everyone who contributed to the task: its implementer, a follow-up or
   rework by another worker, and an interrupted attempt whose commits were
   kept. Compare the reviewer with that list, not with the planned first
   choice; a change of implementer can rule out the planned reviewer. Prefer a
   reviewer on a model none of them used. Keep every stricter rule: a separate
   actor and profile, the reviewer the assignment names, and, under
   `require_different_review_publisher`, a known publisher that differs from
   every contributor's. Naming another reviewer is an explicit change to the
   assignment.

### Worked example: mixed first choices

Subtasks A to D form a serial lane in that order. Models X, Y and Z have
different publishers. Worker 1 runs X in client One, and worker 2 runs Y in
client Two. Reviewer 1 runs X in client Two, and reviewer 2 runs Z in client
One. All four have their own actor and profile.

| Subtask | Planned: first choice, reviewer | Range | Actual implementer | Actual reviewer |
| --- | --- | --- | --- | --- |
| A | X, Z | `base..a2` | Worker 1, X, client One | Reviewer 2, Z, client One |
| B | X, Z | `a2..b1` | Worker 1, X, client One | Reviewer 2, Z, client One |
| C | Y, X | `b1..c3` | Worker 1, X, client One | Reviewer 2, Z, client One |
| D | Y, X | `c3..d1` | Worker 2, Y, client Two | Reviewer 1, X, client Two |

- **Grouping.** A and B share a first choice, so worker 1 takes both. The first
  choice changes at C.
- **Deviation.** Before C started, Y's quota was exhausted until a later reset,
  and C could not wait. X met C's requirements, so the PM moved C to worker 1
  and recorded the reason. By D the quota had reset, so D kept its first choice.
- **Reviewer.** C's planned reviewer runs X. It differs from the planned Y but
  not from the X that did the work, so the PM named reviewer 2. That reviewer
  shares client One with worker 1, which does not matter. Reviewer 1 uses
  another client than worker 1, which would not have helped.
- **Later contributor.** If worker 2 adds a follow-up commit for A after D, A
  gains the range `d1..a3` and a second contributor on Y. A's reviewer must now
  be independent of X and Y; reviewer 2 still is, and reviews the new range.

Write one record per task, with full commit IDs. For C:

```text
Planned: first choice Y, reviewer X.
Changed: Y's quota exhausted until <reset time>; decided by <PM> on <date>.
Implementer: worker 1, model X with effort, client One (self-reported).
Other contributors: none.
Range: <b1>..<c3>, pull request <URL>.
Reviewer: reviewer 2, model Z with effort, client One (self-reported).
Verdict: pass, with the result for each criterion.
```

In a coordinator run this goes into the fields that [Run as a
coordinator](system-map-and-authority.md#run-as-a-coordinator) names.
Otherwise the run, the submission and the verdict carry the actual models and
the range, and your assignment rationale carries the reason for the change.

### Worked example: green alone, red together

Tasks A and B start from base `m0`, on separate branches and with separate
workers. The PM joins them in one pull request without an integration task.
Meanwhile the base gains `m1`.

| Change | Alone | What it affects |
| --- | --- | --- |
| A renames a column of an exported report | Green on `m0`, review passed | The report's output |
| B adds a check that reads the old column name | Green on `m0`, review passed | Reads that output |
| `m1` makes a new setting required, and B's code starts without it | Green on the base | A setting B needs |

- **Together.** A and B change different files, so they merge without a
  conflict. The full tests still fail twice: B's check cannot find the column,
  and B's code lacks the setting. The two separate passes showed neither.
- **What the PM does.** The PM has A, B and `m1` combined at head `c1` and the
  full tests run before the final review. Both failures belong to B. Its worker
  adds a fix, `c2`, which is reviewed for B. The full tests pass at `c2`, and
  the reviewer confirms `c2` as the combined head.
- **The next overlapping pull request.** Another pull request, green on `m0`,
  adds a second reader of the report. It waits for the base's successful run
  after the merge, is refreshed from that commit, and needs its own run and
  confirmation. Its green run on `m0` no longer counts, and a run that the
  refresh canceled never did.
- **An unrelated pull request.** Another one, also green on `m0`, corrects a
  help page that nothing above reads or generates. Nothing overlaps, so its run
  and review stand and it merges without a refresh.

The merge note for the first pull request lets someone in another session check
all of this without asking the PM:

```text
Base checked: <m1>; the head contains <m1>
Reviewed: <m0>..<a1> for A, <m0>..<b1> and <c1>..<c2> for B, by <reviewer>
Combined head: <c2>, confirmed by <reviewer>
CI: <run URL>, completed, success, for <c2>
Overlap: the required setting from <m1>, refreshed in <c1>
After the merge: <m2>, <run URL>, success
```

### Worked example: commits after the verdict

Subtasks A and B are a serial lane, submitted as commit ranges. Reviewer R
passed both and confirmed the batch head `b2`. Task C has its own pull request,
its submission names that pull request at `c1`, and R's pass on `c1` is a held
approval. The project has no publisher policy and no rule for a review of every
commit.

| What happens then | Row | What the PM does |
| --- | --- | --- |
| R finds a wrong limit in A, and the worker corrects it | Behavior change | A comes back as rework. R reviews the correction and what uses the limit on the new head |
| CI fails on `b2` because B's code misses a setting | Behavior change | Sends the fix to R as a new range of B |
| CI fails on `b2` because a new test writes to a folder that does not exist there. The fix changes only that path in the test | Narrow test-only correction | Compares the heads, and writes the note below |
| The same fix is needed for C | Narrow test-only correction | Has R send C back. C is submitted again at `c2`, and R gives a new verdict |
| The base renamed a field that B reads. The merge has no conflict, and the full tests fail | Conflict resolution, because of the overlap | Sends the merge and the fix to R, who confirms the new combined head |
| The base gained only an unrelated help page, and this pull request is the last of the release, so it must contain the current base | Clean base integration | For the lane: has a worker merge the base, then compares the heads. For C: has R send C back, for a new submission and a new verdict |
| The owner decides after R's pass that B must refuse an empty value | Changed decision | Has R send B back, updates B's brief, queues the rework again, and gets a new verdict, also if the code already refuses it |
| The worker's quota ends. Another worker continues A in another client and adds a commit | Behavior change | Sends the commit to R after checking that R is independent of the second worker too. R's pass still covers only the earlier range |
| R's session ends. R continues in another client, with the same actor | Only the client changed | Nothing: R's verdict stays R's, for the same head |
| R is replaced by reviewer S | A new reviewer | S reviews the work and gives its own verdict. R's pass is not S's |

The PM's note for the third case:

```text
Later commits: <b2>..<b3>, narrow test-only correction
Changed files: <path of the test>
Decided by: <PM>, comparison of the whole difference, <date>
Permitted by: A and B are submitted as commit ranges; no publisher policy and no rule for a review of every commit
Remaining risks: the test was not repeated on another operating system
Combined head: <b3>; <b2> confirmed by <reviewer>
CI: <run URL>, completed, success, for <b3>
```

## Return Work for Rework

In assigned-work v1:

1. The reviewer's Request changes verdict names the rework actor, rank,
   evidence, reason, and current task/review versions.
2. That transaction transitions `resolved -> active`, fulfills the
   verification assignment, and reports the rework decision. A queued assignment
   has `queue_class=rework`. For a held `rework_handoff`, follow the reason codes
   and next action in the receipt. From the second rejection on, first [decide
   before another round](#decide-before-another-round).
3. Check the returned actor, queue rank, and rejection evidence. To change the
   owner or rank, or to add a not-before condition the verdict schema does not
   carry, update the queued rework assignment with its current queue revision
   as a separate idempotent PM action.
4. Confirm that no old execution claim or run remains current.
5. Re-read the worker queue and require the server to surface the item as rework, not normal planned work.

For model-aware rework, require the rejection transaction or follow-up routing
flow to preserve the prior assessment, assignment, run, routing snapshot, and
failure reason as lineage. Read the immutable assessment history and create the
one current assessment required by the reopened task version before generating
a fresh execution preview and selecting the rework actor/binding. Preserve the
prior review floor. Change the required model envelope only through that new
current assessment backed by evidence; never copy an empty routing snapshot or
silently reuse the prior candidate list.

In supervised v0:

1. Append the rejection evidence before status change.
2. Let the accountable PM or human transition `resolved -> active` with the current task version and reason.
3. Hand the explicit task ID to one unique worker under supervision.
4. Start a new run without repeating the cosmetic `planned -> active` transition.
5. Track the manual rework owner because the current global ready list contains only planned tasks.

Never leave rejected active work without an explicit next owner. Never reset it to `planned` merely to make it appear in the ready list.

### Decide before another round

After the second formal rejection of a task, and after every further one, make and
record one decision before the next round starts. Sending the same work back
unchanged is not a decision that you can make.

**What counts.** Count what WorkChord counts: every recorded Request changes on this
task, from an agent or a person, over its whole life. A Request changes that only
returned the task for a new head or a changed brief counts too. An advisory, a
failed or interrupted run, `return_for_evidence` and a verdict that was only
reported to you do not count. A held receipt shows the count as
`rejected_candidates`. Otherwise count the entries with the verdict `reject` in
`GET /api/tasks/{task_id}/reviews`.

**What WorkChord does.** The limit is `escalate_after_failed_runs` in
`brief.routing`, 2 when nothing else is set. Despite its name, it is compared with
the rejections and not with runs.

| Situation | What WorkChord does | What you do |
| --- | --- | --- |
| A reviewer agent's rejection reaches the limit | Makes the task Active, queues no rework, and returns `rework_handoff` as `held` with `rework_retry_budget_exhausted`. `agent_list_recovery_tasks` lists the task. Every later rejection is held too | Decide, then dispatch yourself |
| The limit is higher than 2, and the second rejection arrives | Queues the rework for the same worker, who can begin at once | Cancel the queued assignment, then decide. When the worker has begun, ask it to stop and end the run itself. Keep the limit at 2 to avoid this |
| The limit is 1 | Holds the first rejection already | Settle the hold. The decision below is due from the second rejection |
| A person requests changes | Makes the task Active and queues nothing, whatever the count | Count, decide, then dispatch |

Raising the limit, or replacing the task to start a new count, is not a decision.
When the last rejection only returned the task for a change that the owner had
decided, that answer is the decision: record it as the question to the owner, with
its answer.

**Choose one.** Read all rejections of the task together first, not only the last.

| What they show | Decision | How |
| --- | --- | --- |
| Findings keep coming from work that the brief did not ask for | **Smaller scope** | Move the work beyond the acceptance criteria to Triage, name it in the brief's `exclusions`, and have it taken out of the candidate. The criteria stay as they are |
| The same reasoning, context or tool gap returns, or this worker does not get further, unless the next row fits | **Another model or worker** | Another model only on the evidence that [Handle model evidence and escalation](#handle-model-evidence-and-escalation) asks for: take the next entry of `escalation` in `brief.routing`, or do what `after_last_rung` there says when none is left (ask the owner when it says nothing). Change it as in step 3 of [Route models across a batch](#route-models-across-a-batch), and check the reviewer against every contributor again |
| Each rejection finds another form of one fault in the rule itself, such as one more missing exception | **A question to the owner** about the design, not another repair | Search for further forms first. Offer a design that removes the cause, such as the rule turned round, beside the repair of the known forms; ask as in the next row |
| A criterion is unclear, contradictory or cannot be met, the cost is no longer what the owner expects, or you want to go on with the same scope and worker | **A question to the owner** | Ask one question with the options and what each costs. Dispatch nothing until the answer is there |

Never weaken an acceptance criterion without the owner's decision. Dropping one of
its clauses, moving one to another task, accepting less evidence than its
verification asks for, or leaving a part out of the matrix weakens it. Moving work
to Triage that no criterion asks for does not.

**Record it.** Put this into the `reason` of the assignment for the next round, where
the worker reads it, and into the decisions of a project update. For a question to
the owner there is no assignment yet, so the project update carries it. Record the
answer as in [Record an owner's
approval](intake-planning-and-task-briefs.md#record-an-owners-approval), after the
change of the brief that it causes. In a coordinator run without assignments, use the
run journal and the worker's handoff instead of the `reason`.

```text
Decision after rejection <count>: <smaller scope, another model or worker, or question to the owner>
Rejections: <date, criterion (or none) and cause of each>
Reason: <why this one>
Changed: <brief revision, worker, model>; to Triage: <IDs, or none>
Criteria: unchanged, or <what changed, by which decision of the owner>
Question: <only for the owner: the question, the options and their costs, and later the answer>
Matrix: version <n> for brief revision <n>, signed by <reviewer> and <PM>, full text in <place>; or not agreed yet
Next: <who does what>
```

**Then hand it over.**

1. Change the brief first when the decision needs it. Where other work is issued
   below this task or waits for it, the change can stop that work: see
   [Changes that make issued work stale](assignment-scheduling-and-delivery-control.md#changes-that-make-issued-work-stale).
2. Agree on the matrix for the current brief, as in [Acceptance
   matrix](#acceptance-matrix). Start from the version that the reviewer proposed
   with its verdict, and send it the current brief with your changes.
3. [Check the handoff](#check-the-handoff).
4. Create the assignment with `purpose` `execution` and `queue_class` `rework`. Under
   enforced model-aware routing, use a fresh preview as described above.
5. Name the matrix version again in the `reason` of the next review assignment.

Example: a task with the four criteria of the [worked
example](#worked-example-four-criteria-two-findings) was rejected twice.

| What the two rejections show | Recorded decision |
| --- | --- |
| Both came from a sorting option that no criterion asks for | `Decision after rejection 2: smaller scope. Rejections: day 2, no criterion, wrong order; day 4, no criterion, order lost on a failed read. Reason: both came from the sorting option, which no criterion asks for. Changed: brief revision 4, sorting excluded; to Triage: item 12. Criteria: unchanged. Matrix: version 3 for brief revision 4, signed by R and P. Next: worker W removes the option` |
| The worker twice fixed one case and broke the other, although both were in its context | `Decision after rejection 2: another model or worker. Rejections: day 2, K3, member missing; day 4, K3, contact invented. Reason: the two cases were never reasoned about together; no access or dependency problem. Changed: worker V on the next model of the ladder; to Triage: none. Criteria: unchanged. Matrix: version 2 for brief revision 3, signed by R and P. Next: worker V` |
| The reviewer and the worker read "last verified contact" differently, and the brief allows both | `Decision after rejection 2: question to the owner. Rejections: day 2 and day 4, K3, how old a contact may be. Reason: K3 allows both readings. Changed: nothing yet; to Triage: none. Criteria: unchanged until the answer. Question: does a contact older than a day still count? Yes keeps the current code; no needs an age check. Matrix: version 1 proposed by R, not signed by P. Next: the owner answers, then P` |

## Acceptance Matrix

<!-- BEGIN SHARED: ACCEPTANCE-MATRIX -->
<!-- The PM, worker and reviewer packages carry this section with the same bytes. Change all three copies together. -->

An acceptance matrix is a finite list of cases that the PM, the worker and the
reviewer use as one definition of done. It is required before a task that was
formally rejected twice goes back to a worker, and useful earlier. A formal
rejection is a recorded Request changes. The matrix explains the criteria and
replaces none of them: when a row and a criterion disagree, the criterion counts
and the matrix gets a new version.

### Write the matrix

```json
{"version": 1, "task": "<task ID>", "brief_revision": 3,
 "scope": "<what this round covers, and what it leaves out>",
 "contract": "<the interface or runtime contract that expected results rely on, with its version>",
 "rows": [
  {"id": "1a", "criterion": "<criterion ID>", "revision": 1, "kind": "positive",
   "input": "<a supported state or input, and how it arises>", "expected": "<the result, and who acts next>",
   "failure": "<what a wrong result looks like>", "evidence": "<the check that shows the result>"}
 ],
 "sign_off": {
  "reviewer": {"actor": "<name>", "version": 1, "brief_revision": 3, "date": "<date>"},
  "pm": {"actor": "<name>", "version": 1, "brief_revision": 3, "date": "<date>"}}}
```

- **Cover every criterion.** Each current criterion, at its current revision, has
  at least one `positive` row, a supported input that must work, and one
  `negative` row, an input or a state that must be refused or must not count as
  done. Every clause of a criterion needs a row.
- **Take the expected result from the criterion** or from the contract it relies
  on, never from what the candidate happens to do.
- **Use supported inputs only,** and say how each one arises. An input is supported
  when the brief, the contract or a real run shows that it can occur. That includes a
  real failure, such as a service that stops. An input that nobody can show to be
  supported is a disputed assumption, as in [Classify each
  finding](#classify-each-finding).
- **Never change a signed version.** A changed row or a new brief revision makes
  the next version, and both sign that one. The reviewer can propose a version, and
  the PM settles its rows. A version is in force only when both signed it.

### Sign it twice

| Who signs | What the signature says | Where it is recorded |
| --- | --- | --- |
| Reviewer | The rows cover every criterion, and I test against them. It is not a verdict and promises none | In the `evidence` of a Request changes that proposes this version, as `acceptance_matrix_proposal`. For a version agreed later, in the reviewer's answer to the PM: the PM copies it word for word next to its own signature, and the reviewer repeats it in the evidence of its next verdict. A person who reviews can use a task comment instead |
| PM | The rows fit the current brief, and no criterion is weakened | In the `reason` of the rework assignment, written before the assignment is created. For a version agreed after the submission, in the `reason` of the review assignment. The PM can update the `reason` of an assignment that is still queued |

- The two are different actors, and neither signs for the other. Agreeing on the
  cases is not doing the work, so the reviewer stays independent.
- A reviewer agent without a live review assignment can neither read nor write the
  task, and WorkChord has no channel between the two. The PM sends it the matrix and
  the current brief, and gets its answer, through the person or the coordinator that
  runs the reviewer's session.
- The `reason` holds up to 8,000 characters, and the whole `evidence` of a verdict up
  to 32,768 bytes. Name in the `reason` the version, the brief revision and the place
  of the full matrix: the verdict that proposed exactly this version, the `reason`
  itself, or a versioned document that all three can open.
- In a coordinator run whose worker and reviewer hold no agent keys, the coordinator
  keeps the matrix and both signatures in the run journal and gives both roles the
  same text.

### Check the handoff

WorkChord stores this text and checks none of it. The PM checks before it
dispatches, the worker before it begins, and the reviewer before it reviews. One
mismatch stops the handoff: do not dispatch, begin or judge the work, and tell the PM
which row of this table fits. A failure that the reviewer finds during its review is
not a mismatch: it blocks by itself, as in [Classify each
finding](#classify-each-finding). A Request changes that only returns stale work is
allowed too, because it judges nothing.

| Mismatch | Who must act |
| --- | --- |
| A current criterion, one of its clauses, or its positive or negative row is missing | The PM writes the next version, then both sign |
| A contract failure from an earlier verdict has no row when the next round is about to start | The PM writes the next version with a row for it, then both sign |
| The reviewer's signature is missing or names another version or brief revision | The reviewer, when the PM asks it |
| The PM's signature is missing or names another version or brief revision | The PM |
| One actor signed for both | The PM gets the signature of the reviewer itself |
| The task's brief revision is newer than the matrix | The PM writes the next version for the current brief, then both sign. When the work is already submitted, the PM first has the task sent back, as for every changed decision |
| The rows differ from the rows that were signed under the same version | The PM settles the rows as the next version, then both sign |

### Classify each finding

These classes sort findings about the result. Missing evidence, a wrong delivery
trace and work outside the scope stay grounds for Request changes of their own.

| Class | It fits when | What follows |
| --- | --- | --- |
| **Contract failure** | You reproduced it with a supported input, and a criterion, or the contract it relies on, states another result | It blocks |
| **Disputed assumption** | The criterion and the contract do not state the result, two sources disagree, or nobody can show that the input is supported | It neither passes nor blocks yet. The PM decides. When nothing else stands against a pass, the reviewer holds the verdict until then. Next to a contract failure, the reviewer requests changes at once, and the PM decides before the next round |
| **Optional hardening** | The criteria are met without it | It goes to Triage and never blocks |

- **Cite the contract and the provenance.** Name the criterion and the words of the
  contract that apply, or say that the contract is silent. Name how the input arose:
  a real run, a supported response, or a state made by hand.
- **Return all contract failures together,** each with its criterion, input,
  reproduction, expected and observed result. List disputed assumptions and
  optional hardening apart from them.
- **The matrix limits the agreed cases, not what the reviewer may find.** A new
  contract failure blocks although no row covers it, when it names its criterion
  and a reproduction. For a regression that no criterion names, cite the revision
  at which the behavior still worked and the criterion whose change broke it. Every
  such failure gets a row in the next version.
- **The PM decides a disputed assumption** in one of three ways, and tells the
  reviewer the answer and its reason. A criterion or the contract does state the
  result, and the input is supported: it is a contract failure, with a row. The input
  is not supported, or no criterion asks for the result: it is optional hardening. The
  answer would change a criterion: the owner decides. The reviewer cites the answer in
  its verdict.
- **The PM cannot turn a contract failure into something optional.** When the PM
  disagrees and the reviewer still holds that a criterion's own words are not met, the
  reviewer records its verdict, and the owner decides before the next round. Only the
  owner can drop or weaken a criterion or one of its clauses.

### Bind each result to its candidate

A result counts only for the head, the matrix version and the brief revision that
it names, unless the rules for later commits let an earlier check stand. Then name
that check, its head and the reason. The worker's submission, an advisory and the formal verdict use the same
rows and the same form, next to the criterion results and checks they already carry:

```json
{"acceptance_matrix": {"version": 2, "brief_revision": 3, "head": "<full SHA, or the version of the deliverable>",
  "rows": [{"id": "1a", "result": "pass", "check": "<id of the check>"}],
  "earlier_findings": [{"finding": "<name>", "state": "fixed, open, or in Triage", "shown_by": "<check, or Triage ID>"}]}}
```

A row's `result` is `pass`, `fail` or `not_checked`.

An **advisory** is a review that the PM asks for before the submission, for example
before CI runs. It is a report to the PM. WorkChord does not record or count it,
and it never permits acceptance. The formal verdict is always given separately, by
the assigned reviewer, for the submitted candidate:

| Since the advisory or the last review | The formal reviewer |
| --- | --- |
| Head, matrix version and brief revision are the same | Gives its own verdict. It can refer to checks that it ran itself at this head. Results of anyone else are claims to check, and everything the advisory could not show, such as the CI run, still has to be shown |
| The head changed | Compares the two heads by the rules for later commits, also after an advisory, and checks at the new head every row that the change can affect |
| The matrix version changed | Checks the handoff, then every new or changed row |
| The brief revision changed | Stops and tells the PM: the handoff is stale |

Keep every earlier finding in the list until it is shown to be fixed or is in
Triage. A finding that is no longer mentioned is not fixed. One that was fixed at an
earlier head is checked again when a later change can affect it.

### Know when it is done

The work is done for the matrix when, for one head, every row of the signed version
passes in the reviewer's own check (made at that head, or standing by the rules for
later commits), every criterion is met, and no contract failure and no disputed
assumption is open. No further round follows for optional
hardening. Every other condition of a pass still applies.

### Worked example: four criteria, two findings

A command reports whether each member of a team can take work. Its criteria:

- **K1:** the report lists every configured member once and tells unconfigured from
  disconnected.
- **K2:** work starts only when the team data agrees.
- **K3:** the report keeps the last verified contact of each member and shows
  readiness with its reason.
- **K4:** a repeated run changes nothing.

The reviewer proposed version 1 with the second Request changes, and the PM
corrected row 3b. Both signed version 2:

```json
{"version": 2, "task": "T", "brief_revision": 3,
 "scope": "The report and the start check. Sorting and layout are left out.",
 "contract": "Team status interface, version 1",
 "rows": [
  {"id": "1a", "criterion": "K1", "revision": 1, "kind": "positive",
   "input": "One connected member and one that was never set up", "expected": "Two lines: connected, and not configured",
   "failure": "The second line says disconnected", "evidence": "Run on a seeded team"},
  {"id": "1b", "criterion": "K1", "revision": 1, "kind": "negative",
   "input": "A configured member whose runtime stopped", "expected": "Not reported as unconfigured",
   "failure": "The operator is told to set the member up again", "evidence": "Stop the runtime, run again"},
  {"id": "2a", "criterion": "K2", "revision": 1, "kind": "positive",
   "input": "All reads name the same identity", "expected": "The start is allowed",
   "failure": "A refusal without a conflict", "evidence": "Start on a seeded team"},
  {"id": "2b", "criterion": "K2", "revision": 1, "kind": "negative",
   "input": "Two reads name different identities for one member", "expected": "The start is refused and names the conflict",
   "failure": "The first identity gets the work", "evidence": "Start with two registered identities"},
  {"id": "3a", "criterion": "K3", "revision": 1, "kind": "positive",
   "input": "A member verified earlier, and the current read fails", "expected": "Still listed, with the last contact and the failed read",
   "failure": "The member is missing", "evidence": "Verify, make the read fail, run again"},
  {"id": "3b", "criterion": "K3", "revision": 1, "kind": "negative",
   "input": "A member never verified, and the current read fails", "expected": "Not shown as ready, and no contact given",
   "failure": "A contact that nobody verified", "evidence": "Make the first read fail"},
  {"id": "4a", "criterion": "K4", "revision": 1, "kind": "positive",
   "input": "Two runs on an unchanged team", "expected": "The same report, and no record changed",
   "failure": "A second record", "evidence": "Compare the records before and after"},
  {"id": "4b", "criterion": "K4", "revision": 1, "kind": "negative",
   "input": "A second run while a start is in progress", "expected": "No second start",
   "failure": "Two starts for one task", "evidence": "Two runs at the same time"}
 ],
 "sign_off": {
  "reviewer": {"actor": "R", "version": 2, "brief_revision": 3, "date": "day 5"},
  "pm": {"actor": "P", "version": 2, "brief_revision": 3, "date": "day 5"}}}
```

| Finding | Contract and provenance | Class and next step |
| --- | --- | --- |
| A member verified earlier disappears when a read fails | K3 says "keeps the last verified contact", row 3a. A real read failed. Expected: still listed, with the failed read. Observed: no line | Contract failure. It blocks |
| A record that says ready and also carries an old blocker is shown as ready | K3 does not say which one counts, and the interface does not say whether both can occur. The record was written by hand, and no real response had both | Disputed assumption. The PM asks who owns the interface. "Never both": no row, and a guard against it goes to Triage. "Both can occur": the PM settles the expected result from K3, or asks the owner, and a negative row enters version 3 |

What later changes do to version 2:

| What happens | Result |
| --- | --- |
| The advisory passed all rows at head `a1`, and `a1` is submitted | The reviewer gives its own verdict for `a1`, with the CI run. The advisory accepts nothing |
| The submitted head is `a2` | The rows that the change can affect are checked at `a2`. The first finding stays listed until 3a passes there |
| At `a2` a renamed member is listed twice, and no row covers it | A new contract failure of K1 ("once") with its reproduction. It blocks, and row 1c enters version 3 |
| The owner adds a clause to K3, so the brief has revision 4 | The handoff is stale. The worker does not begin. The PM writes version 3 for revision 4, and both sign |
<!-- END SHARED: ACCEPTANCE-MATRIX -->

## Reconcile the Pull Request and Replace Unattributable Work

### Link the pull request when it opens

As soon as a pull request opens, record its GitHub URL on the WorkChord task,
but not while the task has a queued or running assignment, a review included: a
link added by hand [stops that work](assignment-scheduling-and-delivery-control.md#changes-that-make-issued-work-stale).
For work under way, link after the submission and before you assign the review.
Repeat for each pull request that delivers work for the task. On the task page,
paste the URL under **External links** and select **Link**. The PM agent can use
`workspace_create_task_github_link` with `task_id`, `url`, `idempotency_key`,
`rationale` and `correlation_id`. REST uses
`POST /api/tasks/{task_id}/external-links/github` with `{"url": "<GitHub PR URL>"}`.

What GitHub later reports on a linked pull request, by webhook or catch-up, is
recorded on the task too. An update of a pull request that was linked when a
running attempt began keeps that attempt current; its submission must then deliver
the recorded head. A catch-up whose read fails, and an update that triggers a
status rule, stop a running attempt. A recorded update also stops a queued review
or assignment: run catch-up before you create one, or cancel the stale one and
create it again.

Read the task's GitHub reconciliation and find the entry for the normalized PR
URL. If the PR is `unobserved`, the observation is stale or the entry reports
`observation_failed`, run catch-up and check that the entry shows the current
`state`, expected `target_branch` and a populated `observed_at`. If
`observation_failed` persists, investigate the provider error before relying on
the recorded state. After merge, check for `state` of `merged` and a populated
`merge_commit_sha` for each linked PR. An enabled project merge rule moves
eligible Active work to Implemented after every linked PR has merged into the
rule's target branch. That moves the task to Implemented, never to Accepted: the
independent reviewer still records acceptance against the current delivery
evidence, and closes a held approval after the merge.

### Read the GitHub reconciliation

`GET /api/tasks/{task_id}/github-reconciliation` compares what each run submitted with what GitHub last showed for the task's linked pull requests. It is a read-through view of stored observations. Each pull request entry carries `state` (`open`, `draft`, `merged`, `closed_unmerged`, `unobserved`), the submitted and observed head SHA, `target_branch`, `checks`, `merged`, `merge_commit_sha`, `observed_at`, `review`, `differences`, `next_owner` and `next_action`. Differences include `never_observed`, `observation_failed`, `head_differs_from_submission`, `checks_not_observed_for_head`, `merged_without_acceptance`, `closed_without_merge` and `task_replaced`. `next_owner` is `pm`, `worker`, `reviewer` or `none`. The view also carries `task_status`, `accepted`, `merge_hold` (the hold on a resolved task, `null` once the merge counts) and `merge_approval` (the task's latest approval receipt, or `null`). The PM reads this view for the reviewer, who cannot.

The PM agent reads this view with `agent_get_github_reconciliation` and runs `agent_run_github_catch_up` (`POST /api/tasks/{task_id}/github-reconciliation/catch-up`), which reads the task's own pull requests from GitHub for events a deployment never received, then returns the same view. A person can run the same from the task page (**Run catch-up**, with edit access). Use it when an entry is `unobserved` or its checks are not observed for the current head. A catch-up reads up to 25 linked pull requests first and records the observations in one task-context revision; a provider error is cached per link and the call still succeeds. Acceptance is kept across an observed merge when the observed head equals the latest submitted commit; a head pushed after acceptance, or a missing head, makes it stale.

When a merge has been observed and the task is awaiting review, the reconciliation shows `merged_without_acceptance`. The independent verdict on the current delivery is required before the task can be Accepted: either a pass now that the merge is recorded, or the reviewer closing a pending approval. If the head differs from the submitted commit, [send the task back](#send-an-implemented-task-back-for-a-new-head) so that the worker submits the current head before review. The task's `merge_hold` and the reconciliation's `merge_hold` both clear only when the merge counts as described in [Wait for the merge before acceptance](#wait-for-the-merge-before-acceptance).

### Replace unattributable work

When a task's runs lack the model attribution the review policy needs, the task can never be accepted. The project's PM actor, a project manager or a workspace operator records a clean replacement: create the replacement as an ordinary planned task in the same project (and milestone), then send `agent_record_task_replacement` (`POST /api/agent/planning/tasks/{original_id}/replacement`, or `POST /api/tasks/{original_id}/replacement` for a person) with `replacement_task_id`, `expected_original_version`, `expected_replacement_version`, `reason`, `owner_decision`, `base_commit_url` and `carried_run_ids`. `agent_get_task_replacement` (`GET /api/agent/planning/tasks/{task_id}/replacement`) reads the disposition for either task.

The original must be unaccepted leaf work with no live execution. The command keeps the original with its attempts, withdraws it from delivery counts, and moves schedule and delivery dependents and open release membership to the replacement. Only the replacement can be accepted, and it is reviewed on its own runs plus every carried run. Carrying a run with no attribution keeps the replacement held (`replacement_contribution_unattributed`). Never reopen or review the original.

## Supersede Work Another Task Already Delivered

When another task already delivered the work and is closed or accepted, do not reopen and close the original. Record `POST /api/tasks/{original_id}/supersession` with `{successor_task_id, expected_original_version, expected_successor_version, reason}`; only a project owner or manager, an operator or the project's PM agent decides, and there is no MCP tool for it. The original is withdrawn with its history, a postponed original's postponement is closed, and its dependents, delivery prerequisites, open reactivation requirements and release membership move to the successor, so the deliverable counts once. The successor cannot then be canceled. Task responses show the outcome as `displayed_state: superseded` with `successor_task_id`. Use a replacement (above) instead when the original's work is being redone.

## Record Who Executed Work Delivered Outside Recorded Runs

When resolved work was delivered outside recorded runs, the verifier cannot be selected until its executor is on record. Call `agent_record_manual_provenance` (`POST /api/agent/planning/tasks/{task_id}/manual-provenance`, `planning:write`, planning command headers) with `{expected_version, artifact_revision, executor: {kind: agent, actor_id, model_binding_id?}, head_commit_url, commit_urls, pr_url | base_commit_url, reason}`. Link the pull request to the task first, and list every commit of the pull request in `commit_urls`. You count as a contributor of the work, so the verifier must use a different publisher from yours. A human executor can only be recorded by a signed-in person; ask the owner. The task stays resolved and its version advances, so create the verification assignment again with the new task version. Never cancel and recreate assignments in a loop.

## Follow a Verification Refusal's Next Step

Follow the refusal's `next_step` when supplied. For `409 task_version_conflict`
or a stale brief or artifact revision (`422`), re-read the task and confirm
that the decision and evidence still apply before using the fresh versions.

| Refusal | What to do |
| --- | --- |
| `verification_publisher_unverifiable` | At assignment time with no recorded runs: an owner, operator, project manager or the PM agent records manual provenance. With no recorded model publisher on a run: an owner or operator accepts as owner, or the work is redone. At verdict time: refresh the review assignment; the verifier submits with its own observed model, which must match the selected binding. |
| `verification_candidate_unverifiable` | `manual_provenance` in `missing[].facts`: the work was resolved outside recorded runs; ask the owner who executed it and which pull request and commits carry it, record manual provenance, then create the verification assignment again. `current_human_artifact` in `missing[].facts` only: ask the executor to link exactly one pull request to the task or resubmit the artifact with a pull request or compare URL. `submitted_candidate` in `missing[].facts` only: the task's runs have no exact submitted candidate; the executing agent resubmits its work with its pull request and commits through `agent_submit_my_work` (a provenance record cannot replace a run), or route it to rework or a clean replacement. At verdict time: retry when GitHub is reachable. |
| `verification_independence_unverifiable` | The assigned reviewer submits its own verdict with its own observed model. A replacement history that is too long or cyclic, or a run with no recorded profile, is for an owner decision or a replacement, not a provenance record. |
| `verification_contributors_unverifiable` | Every candidate commit must be attributed to the executor and carry no Co-authored-by trailer; resubmit with a pull request that holds only such commits, or retry when GitHub is reachable. |
| `verified_publisher_review_required` | Assign an agent verifier (record provenance first for work with no recorded runs), or ask a signed-in owner or operator to accept as owner with a reason. |
| `accountable_review_required` | An authorized operator supplies both override headers where that route permits an accountable override, or an eligible person records the decision under their own identity. |
| `command_reason_malformed` | Send `X-Command-Reason` as one printable line. For text outside Latin-1, use `utf-8''` followed by the percent-encoded UTF-8. |
| `agent_protocol_required`, `attributable_reviewer_required` | Route an agent verdict through assigned verification on resolved work. For a human decision or historical record, use an eligible attributed caller as listed above. |
| `independent_review_required` | Another reviewer, one who did not execute or submit the work, reviews it; an agent reviewer needs the verifier role. |
| `owner_acceptance_required`, `owner_override_not_required`, `override_reason_required` | Ask a signed-in workspace owner or operator where the publisher policy applies. Use `/review` for resolved work where the policy is off. Supply a nonblank body `reason` for the owner exception. |
| `acceptance_already_recorded` | Read `/reviews/current` and the review history. A current acceptance already exists. |
| `delivery_merge_pending` | A refused `/owner-acceptance` records no approval. A successful held `/review` returns `accepted_awaiting_merge` and `merge_approval`. A verifier's held pass also records an approval. In either response, follow `merge_hold.next_step` to link, ready or merge the delivery pull request. Run GitHub catch-up and read the task again. A status change cannot bypass the merge check. |
| `merge_approval_not_found`, `merge_approval_closed`, `merge_approval_stale` | The reviewer's close from its approval was refused. Read `merge_approval` in the GitHub reconciliation: `closed` means the task already closed from it, and `stale` (with `stale_reasons`) means the submission or context changed, so the reviewer reviews the current submission again. |
| `review_requires_resolved_leaf` | Review applies to uncanceled leaf work its executor resolved. Read the task's status: wait for the executor to submit it as resolved, or review the leaf tasks instead of a summary, then review again. |
| `task_replaced` | A replaced original is kept for audit and is never accepted. Review the replacement task the refusal names. |
| `package_verification_required`, `package_context_stale` | Verify the authoritative work package against the current task, brief and artifact revisions. Obtain a passing result before retrying acceptance. |
| `brief_evidence_stale` | The recorded evidence belongs to an earlier brief revision. Have the executor record progress against the task's current brief, then review again. |
| `criterion_evidence_missing` | Every current acceptance criterion needs completed progress with evidence. Have the executor record each missing or outdated criterion with its evidence, then review again. |
| `delivery_prerequisites_not_accepted` | Accept each delivery prerequisite the task waits for first: `GET /api/tasks/{task_id}/delivery-dependencies` names them and why each holds. Then accept this work again. |
| `manual_provenance_candidate_unverifiable` | Read `attribution_gap`. For `commit_attribution`, add `offending_sha` to `commit_urls`. For `coauthor_trailer`, the work cannot be attested; tell the owner. For `head_mismatch`, use the pull request's current head. |
| `manual_provenance_pr_not_task_evidence` | Link the pull request to the task first. |
| `manual_provenance_execution_recorded` | The task's runs or executing person already supply provenance; use execution reconciliation or a clean replacement. |
| `manual_provenance_executor_conflict` | The record can only name the person who executed the work (manual execution), and a signed-in person records it; ask the owner. |
| `manual_provenance_human_recorder_required` | Ask a signed-in owner or project manager. |
| `manual_provenance_recorder_unattributable`, `manual_provenance_executor_unattributable` | The binding needs a catalog entry with a publisher; ask the operator. |
| `verification_actor_not_independent`, `verification_profile_not_independent`, `verification_publisher_not_independent`, `verification_specialist_skill_missing`, `reviewer_profile_*` | Assign a verifier that did not contribute and whose profile, publisher and skills fit. |

### Team presence

`agent_team_actor_outside_topology`, `verifier_outside_topology`, `verifier_not_runtime_ready`, `caller_not_runtime_ready`, `caller_not_bound_to_topology` and `model_aware_routing_preview_unavailable` are readiness refusals. Read `non_ready_actors`, `readiness_rule` and `topology_readiness` in the refusal, and `agent_get_team_setup_status`. Have each listed actor with `blocks_this_request: true` fix what its `blocker_codes` name (acknowledge its current handoff, restore its binding) and poll its queue, because an actor is present only within `maximum_runtime_staleness_seconds` of its last poll; then retry. For a verification assignment only the verifier, and a caller that is itself not ready, need to be ready. When model-aware routing is switched off for the deployment, the operator must set `MODEL_AWARE_ROUTING_MODE` to `shadow` or `enforced` and restart.

## Recover Stale or Inconsistent Execution

Prefer the server's idempotent reconciler and typed recovery actions when available. Otherwise stop automated dispatch and assign a human recovery owner.

Do not declare work abandoned from an agent-local elapsed-time heuristic. Use
the server's recovery result and codes, evaluated against server time, lease
expiry, assignment state, run heartbeat/status, and ownership consistency.
Inactivity alone is evidence for review, not authority to cancel or requeue. If
the server cannot make that determination, stop dispatch and give the full
state tuple to the accountable recovery owner.

| Observed state | Required response |
| --- | --- |
| Planned task with expired claim and no run | Re-read readiness; release or let expiry clear under the supported contract, then explicitly redispatch. |
| Active task with no live claim and no running run | Mark recovery-required; choose resume or reassign through an audited action, or postpone it when it must stop but may resume (`agent_postpone_task`); cancel only work that will never be done. Do not silently edit it to planned. |
| Running run with expired or missing claim | Stop worker writes, preserve trace, terminate or reconcile the run, then create recovery work. |
| Resolved task with a running run | Do not verify or close; reconcile the run and task evidence first. |
| Disabled or disconnected actor holding work | Stop dispatch, then take the work away as described in [Take work from disconnected or disabled agents](#take-work-from-disconnected-or-disabled-agents); ask the operator to disable an actor only after it holds no work. |
| Multiple live claims or running runs for one task/actor | Return attention-required, freeze mutations, and escalate with all IDs and timestamps. |
| Claim owner, assignment actor, and run actor disagree | Treat as split-brain ownership; do not choose one locally. |
| Ambiguous timeout during close, rework, or recovery | Refetch task, assignment, review, claim, run, and idempotency result before retrying. |

For each recovery:

1. Capture server time, last task version, assignment/review versions, claim actor/expiry/fence, run IDs/statuses, and last progress.
2. Stop new work for the affected actor or task.
3. Choose the smallest safe typed recovery action.
4. Reuse the same idempotency key only for an identical retried request.
5. Re-read every execution dimension and pipeline placement.
6. Before another attempt starts, [check for
   leftovers](assignment-scheduling-and-delivery-control.md#check-for-leftovers) of
   the stopped one.
7. Record the recovery cause, action, response, next owner, and follow-up prevention.

For model-aware recovery, preserve the original assessment, selected binding,
routing snapshot, run model evidence, and recovery cause. Read the immutable
assessment history, create the one current assessment required by the recovered
task version while preserving the prior review floor, and require a fresh
preview for the recovery assignment. A stale or mismatched binding may require
operator correction, but recovery never grants the PM authority to mutate the
catalog or bypass a hard gate.

Stable `agent_requeue_recovery` /
`POST /api/agent/recovery/{task_id}/requeue` is one audited transaction: it
locks and revalidates the task, refuses a healthy ownership tuple, cancels live
stale assignments and running runs, clears the stale claim, preserves their
history, keeps active work active (or explicitly reopens an inconsistent
resolved task), increments the task fence/version, and creates exactly one
ordered `queue_class=recovery` assignment. Verify every returned canceled ID and
the fresh assignment; never emulate these side effects with separate calls.

Always use the typed recovery GET result as the optimistic command token. Echo
the complete `expected_live_assignment_ids`, `expected_running_run_ids`,
`expected_claim_generation`, and `expected_task_version` into requeue. The live
assignment list includes every purpose participating in the reconciliation
decision. If a live verification assignment or any other ownership changes,
the server rejects the command; refetch and decide explicitly instead of
cancelling it indirectly.

Recovery and assignment writes also require a deterministic idempotency
key, rationale, and correlation ID. Preserve the same three values only for an
exact retry; changing rationale or correlation creates a different audited
request and must not replay the prior command.

A worker's claim-fenced `agent.blocker` task event marks the task Blocked, with its reason and the worker's name in Activity; people see it in My Work → Blocked and the project's blocked count. Decide the response (clarify, fix the dependency, recover, or reassign), then remove the block with Remove block once the cause is resolved. When your deployment offers no agent operation for Remove block, ask a person to do it. Never mark work blocked with a label.

## Take Work from Disconnected or Disabled Agents

Readiness is needed to receive work, never to lose it. When an agent is
disconnected, stale or disabled, take its work away without postponing the task.
Every owner only has to belong to your team; it may be ready, stale or disabled.

| What it holds | How to clear it |
| --- | --- |
| A queued assignment | Cancel it: `agent_update_assignment` with `state` `cancelled`, the current `expected_queue_revision` and a `reason`. This needs only team membership. |
| A stale run, claim or accepted assignment on one task | Read its tuple from `agent_list_recovery_tasks`, then call `agent_release_recovery` (`POST /api/agent/recovery/{task_id}/release`) with `expected_task_version`, `expected_live_assignment_ids`, `expected_running_run_ids`, `expected_claim_generation` and a `reason`. Every call also takes an idempotency key, a rationale and a correlation ID. |
| Everything one actor holds | Call `agent_drain_actor` (`POST /api/agent/actors/{actor_id}/drain`) with `expected_queue_revision` (the actor's current `queue_revision` from `agent_list_actor_roster`) and a `reason`. |

A release cancels the live assignments, ends the running runs, clears the claim
and advances the task version, and it leaves the task active and unowned. The task
is then listed with `released_without_owner` among the `recovery_codes` of
`agent_list_recovery_tasks`. Its response names `cancelled_assignment_ids`,
`cancelled_run_ids`, `released_claim_actor_id` and `released_actor_ids`. A drain
reports `cancelled_assignment_ids`, `cancelled_run_ids`, `released_claim_task_ids`
and `task_ids`. Re-read the task or the actor from the response before you decide
the next step.

- A release needs an active task. Reconcile a resolved task with a requeue.
- A healthy run with a fresh lease is refused, for a release and for a drain: wait
  for the lease to expire. A live verification assignment is also refused for a
  release; cancel or finish it separately.
- A changed ownership tuple or queue revision is refused with a `409`. Read again
  and decide.
- When a runtime is ready, give the work out again with `agent_requeue_recovery` or
  a new assignment.
- Postpone a task only when the work itself should stop.
- Before an operator disables an actor, drain it, or have the operator disable it
  with `drain_held_work=true`. A disable of an actor that still holds work is
  refused otherwise, with the work listed.
- Before changing a task's assignee to another profile, cancel its queued
  execution assignment. A queued assignment for an actor of another profile is
  refused with `assignee_profile_mismatches_queued_assignment`.
- The worker finds its run or claim cancelled with "Released by PM recovery" or
  "Drained from its actor" and stops; it does not reconcile this itself.

Both operations need the `recovery:write` scope and the `agent-work-release-v1`
feature, which `GET /api/auth/me` lists. Without it, cancel queued assignments one
by one and leave stale runs and claims for `agent_requeue_recovery` or the operator.

## Triage Discoveries

Classify worker discoveries before changing the plan:

| Class | PM response |
| --- | --- |
| Blocking | Record the blocker, link it to the source task/run, and decide immediate recovery, dependency, or clarification. A link or prerequisite added to a task [stops issued work](assignment-scheduling-and-delivery-control.md#changes-that-make-issued-work-stale). |
| Confidence-reducing | Record the uncertainty or verification gap; decide whether to expand verification, rework, or accept risk. |
| Non-blocking/out of scope | Create linked Triage intake and keep the current task scope unchanged. |

For discovery Triage, preserve the source task, run, project, iteration, artifact, and originating actor through safe metadata or request-source links. Then check duplicates, classify, convert, defer, decline, or clarify through the normal intake flow. For partial overlap, keep a separate linked item or explicitly decompose under a common accepted parent; do not claim a merge occurred unless the live API exposes and records that action.

Do not silently add discovery work to an active worker's scope.

## Publish Project Updates

Append a structured project update after a meaningful delivery, verification, risk, or recovery decision. Use:

- `health`: `unknown`, `on_track`, `at_risk`, or `off_track` with evidence;
- `summary`: concise stakeholder outcome;
- `progress_text`: completed and active outcomes, not activity volume;
- `risks_text`: impact, likelihood, owner, mitigation, and trigger;
- `decisions_text`: decision, rationale, approver, and date;
- `next_steps_text`: next outcome, owner, and expected time.

Read the current project summary and latest update before appending. Never overwrite history. Re-read update freshness and project target risk after writing.

Keep the records Projects, Roadmap view reads in step with the update. An edit
of the project, such as of its status or dates,
[stops its issued work](assignment-scheduling-and-delivery-control.md#changes-that-make-issued-work-stale):
make it when none is issued. A project update is safe. Change a milestone only
then too.

- Set project `status` to `active` just before its first dispatch, and to `completed` when its outcome is Accepted. A project that still reads `planned` while tasks are Active or Implemented misleads everyone who opens Projects, Roadmap view.
- Set a milestone to `active` before its first task is dispatched and to `completed` after its last task is Accepted.
- Leave `health` at `unknown` only until the first update.
- Change a committed project or milestone target date only with the owner's recorded approval. Report a calculated end that passes the target as a risk instead.

In stable v1, use `POST /api/agent/projects/{project_id}/updates` or
`agent_create_project_update` with `reports:write`, evidence checked,
required rationale and correlation, and a deterministic idempotency key.
REST sends the audit fields in `X-Agent-Rationale` and `X-Correlation-ID`; MCP
uses the named `rationale` and `correlation_id` arguments. Confirm
`created_by_actor_id`, then re-read the update list and project health. If the
live deployment lacks that authorized mutation, return the structured draft to
the human owner and state clearly that no durable update was written.

## Complete the Phase Contract

### Phase 8: Route review, report, and learn

**Preconditions**

- Require a resolved task for normal verification.
- Require a terminal execution run, released claim, submitted artifacts, a delivery trace (commit or pull-request links, or a stated reason why none exists), current versions, and an independent reviewer.

**Required reads**

- Read task/brief, timeline, assignment, claim, run, artifacts, source links,
  project summary, milestone/release state, latest project update, and discovery
  Triage. For model-aware work, also read assessment, routing snapshot, selected
  binding, observed model, trust state, and a fresh verification preview.

**Allowed mutations**

- Create the verification assignment for an independent reviewer, preserving
  model-routing lineage and independent/specialist requirements.
- Adjust the owner, rank, or not-before time of the rework assignment the
  reviewer's verdict created.
- Create linked Triage, perform audited recovery, and append a project update within granted authority.

**Exit and postcondition checks**

- Re-read task status/version, review and execution assignments, routing
  snapshots/model evidence, pipeline, milestone/project progress, project update
  freshness, and new rework/recovery ownership.
- Leave every rejected or recovered task with one explicit next owner.
- Leave every Accepted task with a commit or pull-request link or a stated
  reason why none exists, a current independent pass and, for pull-request work, a
  merge WorkChord verified; leave every task whose reviewer holds an approval
  Implemented with the merge hold named and its next owner; and leave every shipped
  release with its merge pull-request or tag link.

**Evidence and stop rules**

- Record the reviewer, verdict, status transition, project impact, and next owner.
  Record an approval that waits for its merge as waiting, not as accepted.
- Stop when independence is missing, model trust is mismatch, unreported, or
  unverifiable without accepted supervised handling, evidence conflicts, a run
  remains active, current versions are stale, durable rework/recovery is
  unavailable for unattended work, or the project-update write is unauthorized.
