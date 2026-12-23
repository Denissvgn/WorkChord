# Runner Lifecycle

The PM, worker and reviewer roles share this one reference. It fixes who owns
each step for a single candidate (one submitted delivery of one task), which
operations carry the step, what to do when the server does not advertise an
operation, and what evidence moves with each handoff. A runner such as
`workchord-iteration`, a Codex or Claude Code session and a person all follow the
same rules.

## Read What The Server Advertises First

1. Read the live capability response with the role's own agent key. It names the
   actor `role`, the `scopes`, the `api_contract` (`workchord-agent/v1`), the
   `server_version`, the contract `features` and the `lifecycle_actions`. Read
   `GET /api/auth/me` for the server `features` that the capability response does
   not carry.
2. Use an operation only if its row lists your role and you hold the scopes in
   **Scopes**. An **and** requires both scopes. An **or** accepts either one.
   Check every feature in **Needs** against the source in **Advertised by**.
   Do not infer support from a version number, a
   recommended skill version, or the existence of a tool name.
3. When a row is not satisfied, follow its **Without it** column. Availability
   comes from the advertisement, never from probing: do not call an operation to
   find out whether it exists. A `404` or `405` on a route the server did not
   advertise, or an unknown tool, confirms it is unavailable.
4. Stop on an unreadable capability response, an `api_contract` other than
   `workchord-agent/v1`, a disabled actor, a role other than your own, or a missing
   scope. Treat `401` and `403` as stop conditions; never look for broader credentials.
5. When the capability response or `GET /api/auth/me` carries `access_notice`
   with the code `no_project_membership` (REST responses also send the header
   `X-WorkChord-Notice: no_project_membership`), the key's principal holds no
   project role on this managed server. Empty lists and `403` or `404` on
   project records are then expected. Stop: do not retry, and do not report the
   work as missing. Give the PM or the owner the `principal_id` from the notice.
   A workspace owner or operator gives the role. The
   server never grants one itself, and you never grant a role to your own
   principal. The PM grants the roles of other agents ahead of the owner's
   switch to managed sign-in, so that this does not happen.
6. Read capabilities again at the start of each session and after a server
   upgrade. Never copy one server's capability list to another.

<!-- WORKCHORD-RUNNER-OPERATIONS -->

## Who Owns Each Step Of One Candidate

| Step | Owner | Moves on when |
| --- | --- | --- |
| Assign work and name the reviewer | PM, with `assignment-create` | The assignment is queued for the worker |
| Begin, work, renew, submit | Worker, with `work-decision`, `begin`, `renew`, `submit` | `submit` returns `assignment` (the worker's own), `task` (Implemented), `run` and `recovery_required` |
| Queue the review | PM, with `assignment-create` and purpose `verification` | The review assignment is in the reviewer's queue |
| Review and verdict | Reviewer, with `review-queue` and `review-verdict` | The receipt names the fulfilled assignment and the resulting task |
| Open, publish and merge the pull request | The runner's coordinator or a person, never the reviewer | WorkChord records the merge it verified from the provider |
| Read the merge and catch up | PM, with `github-reconciliation` and `github-catch-up` | `merge_hold` is `null` |
| Rework | The task's assignee, unless the receipt names the PM | A new submission of the same task |
| Stale or disconnected work | PM, with `recovery-list`, then `recovery-requeue`, `recovery-release` or `actor-drain` | The task is active again under a named owner, or active and unowned until a runtime is ready |

Every reply names the next owner. Hand over by recording the operation, not by a
comment, a label or a message. Never take a step owned by another role, even when
your scopes would allow it.

## Hand Over One Candidate

- **PM to worker.** For planned or released retained work read
  `reviewer-feasibility` at selection and immediately before the assignment
  or requeue. Hold if the reviewer is blocked, the result is incomplete,
  or the task, assessment, policy, bindings or revisions have changed.
  Keep all quota and execution guards. Check the actual contributors and
  submitted revision with a new verification preview after submission.

- **Worker to reviewer.** `submit` records the evidence, the delivery trace
  (`pr_url`, `branch_url`, `commit_urls`, plus a `delivery_trace` object inside
  `evidence`) and the observed model. With `work-delivery-links-v1` advertised,
  WorkChord links the branch, commits and pull request to the task. Without it,
  send no `branch_url` or `commit_urls`, because an older server refuses unknown
  fields; keep `pr_url` and the `delivery_trace` in `evidence`, and put the branch
  and commit URLs in `artifact_links`.
- **Reviewer to PM and runner.** The verdict receipt carries the fulfilled
  assignment, the task and, when present, `merge_approval` or `rework_handoff`.
  Report the verdict and the next owner from that receipt.
- **Reviewer to worker.** A rejection returns the task to the worker whose
  submission was reviewed. Moving it to another worker is the PM's decision.

## Review And Merge

Acceptance needs both the reviewer's pass for the exact candidate and a delivery
merge that WorkChord verified from the provider. The server advertises which path
applies.

| Advertised | Path |
| --- | --- |
| `merge-approval-receipt-v1` | **Approve, then close.** A pass for a pull request not yet verified as merged is kept as a non-closing approval. The response carries `merge_approval` and the task stays Implemented. After the verified merge, read `merge-approval`, and when `close_ready` is `true` send `merge-close` with `{assignment_id, approval_id}`, where `approval_id` is the receipt's `id`. |
| Verification features only | **Verdict after merge.** Keep the assessment with the reviewer and send no verdict. The reviewer cannot read reconciliation, so the PM or the runner reports that WorkChord records the verified merge (`merge_hold` is `null`). Then send one `review-verdict`. A pass sent earlier is either refused with `delivery_merge_pending` or closes the task, so never send it. |

Rules for both paths:

- The approval covers one exact candidate. Its `state` is `pending`, `closed` or
  `stale`. A `stale` approval lists `stale_reasons` (`task_not_implemented`,
  `evidence_changed`, `task_context_changed` or `submission_changed`) and can never
  close the task. Review the current submission again.
- `merge_hold` explains why the merge does not count yet. Its reason is one of
  `not_linked`, `draft`, `open`, `closed_unmerged`, `unconfirmed`, `wrong_target`,
  `stale_head` or `too_many_links`. The PM runs `github-catch-up` once, then
  reads `github-reconciliation`. Do not close from a provider's merged flag alone.
- Send `merge-close` and `review-verdict` with an `Idempotency-Key`,
  `X-Agent-Rationale` and `X-Correlation-ID`. Repeat the exact request with the
  same key after a lost response; WorkChord returns the same receipt and closes the
  task once.
- `merge-close` is refused with `merge_approval_not_found`, `merge_approval_closed`,
  `merge_approval_stale` or `delivery_merge_pending`. Re-read the receipt and act
  on its `stale_reasons` or `merge_hold`; do not retry unchanged.
- Accepted means the independent pass and the verified merge. A plain status close
  is refused and names `POST /api/tasks/{task_id}/review`, the closing route for a
  person. A person's Accept and an owner override are refused with
  `delivery_merge_pending` while the pull request is not verified as merged, and an
  owner override records no independent review. Report
  acceptance only from the current review (`GET /api/tasks/{task_id}/reviews/current`
  with `kind` `review` and `verdict` `accept`). Work that was closed before its merge
  returns to Implemented with the task command `hold_for_merge`, which needs project
  manage permission.

## Rework

- A reviewer rejects with the failed criteria in `evidence` and a `reason`. A
  rejection without a reason is refused.
- The receipt's `rework_handoff` says who acts next. `owner_role` `worker` with
  `state` `ready` means the worker's rework assignment is queued. `owner_role`
  `pm` or `state` `held` means the PM decides, using `reason_codes` such as
  `rework_worker_runtime_not_ready` or `rework_retry_budget_exhausted`.
- The worker takes rework only as an assignment it reads from `work-decision`, keeps
  the same branch when the repository allows, and submits again. A new submission
  voids any earlier approval.
- When the reviewer cannot judge the work, `independent_review_required`,
  `verification_actor_not_independent` and `verification_profile_not_independent`
  are final for that reviewer. Report the code to the PM, who routes the review to
  another reviewer.
- On `verification_candidate_stale` or a version `409`, re-read the queue and the
  complete context, then review the changed candidate.

## Evidence

- One result for every current acceptance criterion, each with evidence you
  checked yourself. The verdict also carries `reviewed_candidate_digest` and
  `observed_model` when the review selection asks for them.
- The delivery trace links the task to its branch, commits and pull request, and
  the key `WC-<task-id>` goes both ways.
- When the runtime gives you its own session identifier, declare it once for your
  step: the worker on its running run (`run-harness-session`), the reviewer on its
  verification assignment (`review-harness-session`), as `{kind, session_id}`. Send
  only an identifier the runtime supplied, never a path, a transcript location or a
  credential, and never an invented value. A resumed session declares its new
  identifier after the first. WorkChord records the declaration and does not verify it.
- Evidence holds no key, full prompt or other secret.
- A receipt, not a log line, is the proof that a step happened. Quote the
  assignment, task version and approval IDs from it.

## Replies To Expect

| Reply | Meaning | Act |
| --- | --- | --- |
| Success with the receipt | The step is recorded | Read the receipt, name the next owner |
| `409` with a `code` | The server refused the state | Re-read, follow the code, never retry unchanged |
| `404` or `405` on a route that was not advertised, or no such tool | The server does not have the operation | Use the row's **Without it** text |
| `404` with `agent_resource_not_found` on an advertised route | The record is missing | Re-read the queue or receipt; do not change the review path |
| `400` or `422` | The request failed validation | Correct the request; reuse the same key only for an exact retry |
| `401` or `403` | Wrong key, role or scope | Stop and tell the operator |
| `403` on an agent write route | The scope check runs before request validation, so a missing scope is refused even when the request is also malformed | Fix the credential's scope (ask the operator) before you correct the payload |

## Runner Commands

`workchord-iteration` implements the PM-side and host-side steps above and reads
the same advertisements before it acts. `dispatch` holds when the worker
capabilities are not advertised. `review` chooses the **Approve, then close** path
only when `merge-approval-receipt-v1` is advertised, and `--require-server-approval`
makes it hold instead of falling back. `release` records the deployment on the
release only when the server lists `release-deployments-v1` in `GET /api/auth/me`;
a server that does not list it leaves the evidence in the release journal.
`wait` and `api` only read.
