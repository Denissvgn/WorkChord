# Claim, Run, And Task State

Use this reference for lifecycle mutations. Once work is selected, keep the
procedure low-freedom.

## Keep State Independent

Report the model identifier your runtime actually observed when beginning
assigned work. The supervised request uses `model`. Enforced routing uses
`resolved_model_id` and the selected binding revision. The begin response's
`execution_provenance` records the profile and model publisher the server
could establish at that time. An ambiguous or missing observation leaves the
publisher unresolved. The original run trust state is retained.

On a project requiring different publishers for review, include the actual
final `observed_model` in the submit payload. Report a runtime model change
through the interrupted-work command with the final observed model and
evidence of the work retained. This preserves both contributing publishers
for the next review.

With `review-provenance-v1`, strict projects require `observed_model`
on failures as well as submissions. If the execution has stopped, you can
seal its final observation on a fenced renewal using
`interruption_checkpoint`. Supply the model actually observed,
`output_state` of `no_output` or `retained`, and any retained
`commit_urls`. Keep the receipt. Further submissions on that sealed fence
are refused. PM recovery uses the original authenticated receipt. When the
process stops before recording one, any retained contribution remains
unknown. Report `no_output` only after verifying that this execution
produced no candidate artifacts.

For a PR, submit every commit your run contributed in `commit_urls` and the
immutable head in `commit_url`. For a commit-only delivery, also submit the
immutable `base_commit_url` delimiting your reviewed range. For a document
or dashboard, submit the artifact link with the version or artifact evidence
the reviewer needs to identify what they inspected.

On strict projects, any `Co-authored-by:` trailer on a submitted commit
holds formal acceptance. The server records the offending SHA. Preserve
legitimate credit and the original history when reporting that hold.
Keep the contributor evidence for an ownership-preserving review, or agree
on a genuinely independent implementation with a new candidate. A shared
Git account or editing an existing credit cannot establish who produced the
candidate. Other projects retain their configured review policy.

For code, submit the immutable candidate in `commit_url` and its PR in
`pr_url` when available. Keep evidence of retained work from earlier
attempts. A recovered supervised assignment can return `start_assigned`
in shadow mode. Begin that assignment with its exact queue revision.
For `agent.blocker`, provide the live claim ID and generation. The event
preserves the task version. The authorized PM or person clears the blocker.

- Assignment answers who was dispatched and in what queue position.
- Claim/fence answers who may write now.
- Run answers which execution attempt produced events and artifacts.
- Task status answers where work is in the business lifecycle.

Never treat one as proof of the others. Refresh the full tuple after every
mutation.

A task can also be `postponed`: the PM agent or an operator stopped it, with a
reason and the requirements that must be met before it resumes. Postponing
cancels the live assignments of every purpose, ends the running runs, and
releases the claim with a new claim generation. Treat it like a lost fence:
stop task-bound writes, refetch your work, and do not claim or begin the task
again. The task returns to `planned` (or `resolved`) by itself when its
requirements are met, and its assignment is issued again by the PM. Do not
reactivate it, and do not record an owner decision; a worker cannot.
Changing only a task's milestone does not stale an issued assignment, so keep
working.

## Use Atomic V1 Actions

### Begin

Supply the server-advertised atomic begin action with:

- assignment ID for the selected execution-purpose assignment;
- queue revision from the work decision;
- one deterministic idempotency key for this begin attempt;
- requested lease within advertised limits;
- trace/correlation data and run metadata that contain no secrets;
- the task's branch URL as `branch_url`, as described in
  [Record Where The Code Went](#record-where-the-code-went).

### Record The Harness Session

When the runtime that runs you gives you its own session or conversation
identifier (through its launcher, a hook, or the runtime handoff), send it once
in begin as run metadata:

```json
{"metadata": {"harness": {"kind": "claude-code", "session_id": "<the identifier the runtime gave you>"}}}
```

Use a short lowercase runtime name for `kind`. Keep `trace_id` as your
external run ID: one harness session can serve several assignments, and the
idempotency keys below need an ID per execution attempt. Never guess, derive, or
invent a session identifier, never send a file path or transcript location, and
omit `harness` when the runtime does not give you an identifier.

If the runtime gives you its identifier only after begin, or a resumed session
reports a different identifier, declare it on your running run:
`POST /api/agent/me/runs/{run_id}/harness-sessions` with
`{"kind": "<runtime name>", "session_id": "<the runtime's identifier>"}`, or MCP
`agent_declare_run_harness_session(run_id, kind, session_id)`. Requires the
`run-harness-sessions-v1` feature that `GET /api/auth/me` lists. Without it, a
session identifier can only be sent in begin metadata, so there is no way to add
one later: skip it. Event payloads do not record a harness. A run that began
without a session takes the first declaration as its `harness`; later ones are
listed after it in `harness_sessions`. Repeating a pair changes nothing, and the
response says `recorded: false`. Declare only while your run is running and your
claim is live, and never for another actor's run: the server refuses a terminal run
(`409`), a run whose claim is no longer live (`409`) and another actor's run (`403`).
A run keeps at most 20 sessions. `session_id` is 1 to 255 printable characters with
no `/`, `\` or space, and holds no credential. The value is your declaration so an
independent observer can match your run to its session; WorkChord does not
verify it.

### Record Where The Code Went

Keep the trace from a task to its code in WorkChord, so a person can open the
task and find its branch, commits, and pull request, and can start from a commit
or pull request and find the task. The trace key is the WorkChord task ID,
written `WC-<task-id>`; people see the same task as "Task #<task-id>".

1. **Name the branch with the key** before begin: `wc-<task-id>-<short-slug>`,
   lowercase, under the repository's own branch prefix when it has one (for
   example `feature/wc-42-export-csv`).
2. **Record the branch at begin.** When the live capability response
   advertises `work-delivery-links-v1` and the repository is on GitHub, send the
   branch URL as `branch_url` in begin:
   `https://github.com/<owner>/<repo>/tree/<branch>`. WorkChord links it to the
   task; the begin response returns it in `task.external_links`.
3. **Put the key in commit and pull-request text.** End every commit message
   with the trailer `WorkChord-Task: WC-<task-id>`, and name `WC-<task-id>` in
   the pull request's title or first line, with a link to the task when the
   workspace has a URL people can open. Follow the repository's own rules for
   everything else. When those rules forbid task references in commit or
   pull-request text, leave the text out, keep the links below, and say so in
   the submit evidence.
4. **Record the commits and the pull request at submit.** Push the branch
   first. With `work-delivery-links-v1`, send `branch_url` again, `commit_urls`
   with one URL per commit the task produced
   (`https://github.com/<owner>/<repo>/commit/<full-sha>`, the full 40- or
   64-character SHA from `git log --format=%H <base>..HEAD`), and `pr_url` when a
   pull request exists. WorkChord links each one to the task and skips a link
   the task already has, so resending the branch or an earlier commit is safe.
5. **Repeat the trace in the evidence.** Add a `delivery_trace` object to the
   submit `evidence`, so a reviewer reads the trace next to the
   acceptance-criterion evidence. These are its keys, and each agrees with the
   submit field beside it:

   | Key | Value | Submit field |
   | --- | --- | --- |
   | `repository` | URL of the repository | the repository in every link |
   | `base` | full SHA of the commit your range starts from; after you merged the base branch in again, the base commit you merged | `base_commit_url`, required for a commit range without a pull request |
   | `head` | full SHA of the last commit | `commit_url` |
   | `branch` | name of the branch | `branch_url` |
   | `commits` | full SHAs of every commit after `base` up to and including `head`, oldest first | `commit_urls` |
   | `pull_request` | URL, or `null` when none exists yet; then the `summary` says who opens it | `pr_url`, left out when `null` |
   | `none` | why nothing was delivered to a repository; only in the case of step 7 | no link field |

   When another worker made some of the commits, `commit_urls` names only the
   ones your run contributed, and the `summary` says who made the others.
6. **Without the feature or outside GitHub**, send no `branch_url` or
   `commit_urls`: an older server refuses unknown fields. Put the branch,
   commit, and pull-request URLs in `artifact_links`, the pull request in
   `pr_url`, and the keys of step 5 in `delivery_trace`, where `repository` with
   `branch` and `commits` gives the branch and commit URLs too. Outside GitHub,
   also leave out `base_commit_url`, which takes only a GitHub commit URL.
7. **When the task changes no repository** (an analysis, a decision, a review,
   or content kept outside version control), record no links and give the
   reason as `delivery_trace: {"none": "<why no commit or pull request exists>"}`.
   `none` replaces `head`, `branch`, `commits` and `pull_request`. When your
   checks ran against a repository, add its `repository` and, as `base`, the
   commit they ran on. Commits without a pull request are a delivery: use the
   keys of step 5 and no `none`. Never invent a commit or pull request to fill
   the trace.

For rework, keep the same branch when the repository allows it, and send the new
commits at the next submit; the links from earlier attempts stay on the task.
`base` and `commits` in `delivery_trace` still cover the whole range.

Before the call, compare the task/version returned in complete context with the
assignment's bound task/version. Atomic begin does not accept a caller-supplied
task ID or `expected_task_version`; it locks the assigned task and revalidates
that binding on the server.

When `model-aware-routing-v1` applies, also compare the assignment and context
assessment/policy versions, selected model-binding ID/revision, configured
alias, and required capability envelope. Supply the exact selected binding
ID/revision and the runtime's observed resolved-model identifier through the
live begin contract. The observed identifier is execution evidence, not a model
request and not attestation.

Do not call begin when the assigned binding is missing, disabled, stale,
unavailable to the runtime, or inconsistent with the observed model. Do not
substitute a default, cheaper, newer, or locally preferred model. Return the
typed mismatch/attention evidence and request PM/operator action; workers cannot
change model bindings, task requirements, or assignments.

Accept only a response that returns a consistent accepted assignment, task and
new version, claim ID/generation or fence, expiry, and running run. For
model-aware work, also require the run to preserve the selected binding,
configured alias, observed model, and trust state. Treat these returned values
as authoritative. A `mismatch`, required `unreported`, or unresolved
`unverifiable` state stops task work even if a claim was not granted; re-read
the full tuple before reporting the outcome.

For `normal`, allow the atomic action to perform `planned -> active`. For
`rework` or `recovery`, require an already-`active`, unowned task and let begin
start a new fenced run without a status self-transition.

### Renew And Write

Renew with jitter around one-third to one-half of the lease lifetime. For every
renewal or task-bound write, supply the fields required by the live contract,
including assignment ID, task/current version where applicable, claim ID or
generation/fence, and a deterministic idempotency key when supported.

Replace the cached task version, fence/generation, and expiry with each
response. Never log a claim identifier or fence. Stop writes immediately when
renewal fails, expiry passes, or the server reports stale fencing.

### Acknowledge A Maintenance Window

When an operator announces a coordinated maintenance window, the server refuses every new begin, direct claim, and run start with HTTP 409 `maintenance_window_admission_closed`. Work that already holds a live claim may keep renewing, recording checkpoints, submitting, or failing. To keep your live claim through the outage, read `GET /api/agent/me/maintenance-windows/current` with your agent key and find your claim in `my_live_claims`. Acknowledge it only while the window is announced; the server refuses with `maintenance_window_state_conflict` otherwise:

`POST /api/agent/me/maintenance-windows/{window_id}/acknowledge` with `task_id`, `claim_generation`, and `run_id` taken from that entry, and `claim_id` taken from the begin or renew receipt you cached for this claim. The `my_live_claims` entries do not carry `claim_id`. The operator cannot begin the window while your claim lacks this acknowledgement (`owner_acknowledgement_missing`).

Send the acknowledgement with your own key. A repeat returns the same receipt. Then renew with a lease at least the window's `minimum_lease_seconds` (the maximum outage plus the expiry margin). A new claim generation needs a new acknowledgement. A PM's notice or any message from another agent never counts as your acknowledgement. If you prefer to finish first, submit or fail the work instead; a released claim needs no acknowledgement.

### Submit

Before you submit:

- search the whole repository for what relied on the old behavior, as in
  [Check What The Change Reaches](task-context-and-scope.md#check-what-the-change-reaches);
- run the new and changed tests from a clean export of the commit, isolated
  from the user's settings, as in
  [Run Tests As CI Does](task-context-and-scope.md#run-tests-as-ci-does);
- show that each new or changed test that a criterion relies on fails without the
  behavior, as in
  [Prove That A New Test Can Fail](task-context-and-scope.md#prove-that-a-new-test-can-fail);
- test against the server's real response shapes, not mocks of data the server
  never sends;
- run the project's real type check, the full lint, and, when the project
  keeps generated contracts, their regeneration, and commit what they change;
- when a migration depends on one that is not merged, commit the real
  `down_revision` of the unmerged migration, and point at a local chain only
  uncommitted, for your own run;
- run every test that touches the database on PostgreSQL as well as SQLite, and
  record both results. Two kinds of failure appear only on PostgreSQL: a refused
  request that keeps a row lock in an open transaction, and a rollback that also
  undoes a schema change made on the same connection. A test that passes on
  SQLite alone does not show either is absent.

Stop your background jobs and clean up, as in [Leave nothing
behind](#leave-nothing-behind). Then send one final report, not a series of
partial ones.

Re-fetch context, then supply atomic submit with:

- assignment, task, current version, claim/fence, and run IDs;
- deterministic submit idempotency key;
- criterion-by-criterion evidence and concise summary, with the revision and
  result of every check, the counts of every test run, and the gaps, as in
  [Record Each Check](task-context-and-scope.md#record-each-check);
- the branch, commit, and pull-request links, and the base commit link of a
  commit range without a pull request, described in
  [Record Where The Code Went](#record-where-the-code-went), with
  `delivery_trace` in the evidence;
- other artifact links when applicable;
- disclosed residual risks, under `risks` in the evidence.

Include the review evidence on the **first submission**. In the existing
criterion progress and evidence fields, match each criterion ID and revision
to its observed result and an artifact the reviewer can open. For repository
work, `delivery_trace` identifies the repository, base SHA, exact head, and
published PR when applicable; name the intended base branch in the summary. For
other work, link the versioned deliverable.
Include the check environment, result or receipt, prior findings and remaining
gaps. Link detailed logs from the concise summary.

Identify the assignment, submitting actor and run. Preserve contributor
credit and link authenticated runs to the artifacts they produced. Include
the applicable review policy, assignment type and model trust state visible
in your role context. Label self-reported identity explicitly. Identify the
PM or coordinator read needed for facts outside that context. Keep credentials
and claim fences in their protected transport fields.

When a repeated finding comes back as a set of cases, fix the shared rule
and return the outcome and evidence for each affected case in one submission.
When the task has an [acceptance
matrix](task-context-and-scope.md#acceptance-matrix), run every row at the final
head and return a result for each, also for the rows you did not touch, as in [Bind
each result to its
candidate](task-context-and-scope.md#bind-each-result-to-its-candidate).

Accept only a response that consistently finishes the run, changes
`active -> resolved`, fulfills the assignment, and releases the claim. Leave
`resolved -> closed` to the independent verifier or accountable PM.

A submitted task is Implemented, not accepted, and stays Implemented until its
pull request is merged and the independent reviewer's pass is recorded. Do not
merge the pull request yourself, ask for acceptance, or report the task as done
because the run succeeded; the coordinator or a person publishes and merges it,
and WorkChord records the merge it verified. If the task comes back as rework,
you receive it as a new assignment through `/api/agent/me/work`.

The review covers the commit you submitted. Do not add a commit afterwards on
your own, not even a corrected test or a merge of the base: report the need, and
the PM decides what a later commit requires. When you are asked for one, report
the old and the new head and, for each commit, the files it changes and whether
it changes behavior, resolves a conflict, corrects only a test or only brings in
the base.

### Already True, Verified

Sometimes every acceptance criterion already holds at the base commit, and the
task needs no change. Name that outcome "already true, verified". It is a
verification, never an implementation.

1. **Check every criterion at the base.** Record the base commit (full SHA).
   For each criterion, run the brief's verification checks there and read the
   code at the brief's pointers. When you can find the commit or task that
   delivered the outcome, note it.
2. **Use it only when all criteria hold.** When some criteria hold and others
   do not, this is not the outcome: do the work for the rest, and say in the
   evidence which criteria were already true at the base.
3. **Submit the evidence per criterion.** Submit as usual, with one completed
   `criterion_progress` entry per current criterion whose `evidence` names the
   base SHA, the check you ran and the result you observed. Start the
   `summary` with "Already true, verified".
4. **Claim no change and no delivery.** Make no commit, and send no
   `commit_url`, `commit_urls`, `base_commit_url`, `branch_url` or `pr_url`. Put
   the reason in the evidence as `delivery_trace: {"none": "already true, verified
   at <base SHA>; no change made", "repository": "<URL>", "base": "<base SHA>"}`.
   Never describe the work as implemented or fixed, and never make an
   empty or cosmetic commit to have something to link.
5. **Name the delivering task.** When another task delivered the outcome, name
   it in the summary, so the PM can record a supersession instead.

A submission without a pull request is not held for a merge, so the
reviewer's accepting verdict closes the task at once. Under a supervising
coordinator, give the same facts in your report instead of submitting.

### Fail Or Cancel

Use the typed terminal action with the same assignment/task/claim/run/fence
identity, task version, deterministic idempotency key, outcome, concise error or
reason, artifacts, and recovery signal. Do not manufacture `planned`,
`resolved`, or `closed` status to make a failed run look tidy.

Classify a model-caused failure only when evidence identifies reasoning,
context, modality, or tool insufficiency. Report access denial, missing
credentials, unavailable dependencies, external-service failure, scheduling,
or invalid scope as their actual blocker class. Never request a higher model
tier as a generic retry and never weaken an independent verifier requirement.

## Use Only What Is Yours

Other workers, reviewers and people can work at the same time, on the same
machine or with the same services, also in another client. Use only what you
created for this task or what the PM gave you for it. Under a supervising
coordinator, the coordinator gives it out and takes your reports about it.

- **Your own:** a working copy, an environment, a database or an instance that
  nobody else uses.
- **Exclusive:** something that two users would disturb, such as a service with
  one set of data, a device, a browser whose window, profile or sign-in is
  shared, or a machine that must be quiet for a measurement. It has one assigned
  user at a time.
- **Shared:** something that others rely on too, whoever started it, such as a
  database server, the service that runs your containers, or WorkChord itself.

Know a resource by its machine, by what it reports about itself and by who was
given it for which task. A folder name, a client's own directory or a session
identifier proves none of this.

### Check before you write

Do this before your first write, and again after a restart, a handoff, a
collision or a move to another machine.

1. **Working copy.** Confirm the repository, the branch and the start commit you
   were given, and that every uncommitted change in it is yours or was named to
   you. When you were given none, make one that no other agent uses and report it.
2. **Environment.** Confirm that the dependencies, settings, caches and temporary
   folders your commands write to are your own.
3. **Effective connections.** List each server, database, account and browser that
   your commands reach after inherited variables, settings files, saved sign-ins
   and defaults are applied. Ask the target itself which server, database and
   account it is, with a request that only reads. An address alone does not show
   it. Never print a credential.
4. **Settings of the run.** Give the run its connection settings explicitly and
   remove the inherited ones it does not need. Set them for your own process, not
   for the machine or the user's account.

Write only when every target is your own or assigned to you. When something
differs, or you cannot find out, stop and ask the PM. Do not clean, reset, stash
or switch a working copy to make it fit.

### Take turns on an exclusive resource

- Use it only while the PM names you as its user. It is not free because it looks
  idle, or because an earlier user stopped.
- When you are done, sign out of what you signed in to and tell the PM that it is
  free and in which state you leave it. Only the PM names the next user.

### Pause on a collision

A collision is any sign that someone else uses what you write to, or that you use
what is theirs: a change or commit in your working copy that you did not make,
data you did not write, a lock, a browser page you did not open, or two agents
named for one exclusive resource.

1. Pause the affected operation at once. Go on only with work that does not touch
   the resource.
2. Do not take the resource over, clean it or restart it, and do not end the
   other user's program.
3. Tell the PM the resource and its machine, what you saw and when, what you
   paused and what you may already have changed. When no other work is left,
   report a blocker.
4. Go on when the PM has answered. Check again before you write, and repeat every
   check that ran during the collision: its result proves nothing.

A taken address is no collision when you start an instance of your own: choose a
free address and record it.

### End only what you started

1. **Record it when you start it:** the process, job, task or container ID, the
   command, the start time and the machine. Keep the record where you can read it
   after a restart.
2. **End it by its own ID, one at a time.** Never end anything by name, by a
   pattern or by a list that a search produced. Such a match also hits other
   agents' programs and shared services, and a tool can read an option as one more
   pattern. First confirm that the ID still belongs to your command and start
   time, because systems use IDs again.
3. **Include what it started.** Note the IDs of the processes your job started
   before you end it. Confirm that they are gone, and end one that is left by its
   own ID.
4. **Leave what you cannot show to be yours,** also when an earlier attempt on
   your task left it, and report it to the PM. After a restart, only your record
   shows what you started.
5. **Never stop, restart or reconfigure a shared service without its owner's
   word,** also when it blocks you or runs something of yours. End your own
   container, not the service that runs it. The word is the owner's decision for
   this service and this occasion, given to you or passed on by the PM.
6. **Give every experiment, fuzz run and timing script its own hard time limit**
   when you start it. The limit ends the script and what it started, also when you
   are gone. A client that stops waiting is not a limit: the job runs on.

### Leave nothing behind

Do this before you submit, fail, cancel or hand over, and whenever you stop with
the task unfinished. Clean up what the run created, and only that.

- **Stop your unfinished background jobs,** as in [End only what you
  started](#end-only-what-you-started), or let them finish first. A result that
  did not arrive is a gap. A CI run that the project started for your commit is
  not your job: leave it.
- Never park work in a stash; push a branch instead, so the work survives the
  session and the coordinator can see it.
- Remove the scratch files, databases and containers you created before you
  submit, naming each one explicitly. Do not remove anything you did not create,
  and never remove by pattern or by a wildcard that could match another run's
  files.
- Give each exclusive resource back, as in [Take turns on an exclusive
  resource](#take-turns-on-an-exclusive-resource).
- **Keep a service, a container, a database or a file only when the PM asked for
  it or agreed,** and never an unfinished job. Report what it is, its machine and
  ID, that you started it, why it stays and until when. You end it when the PM no
  longer needs it.
- Keep the task's worktree and branch until the merge is confirmed and the head
  commit's CI run has finished. The task context or the coordinator tells you
  when both have happened; the submission is not that confirmation. Then remove
  the worktree, delete the merged branch locally and on the remote, and remove
  what is left. When you will not learn that, name the worktree, the branch and
  the files that are left in the submission, so that the coordinator can remove
  them.
- **State the result.** Look once more, then write in the summary of the
  submission, or in your report to the coordinator, that no background job of
  yours is left, and list each resource you keep, or say that you keep none. When
  you cannot end a job, do not write this: give the PM its ID, and submit after it
  has ended.

## Use Supervised V0 Only For An Explicit Task

An older compatibility-only deployment may expose separate primitives without
a durable actor assignment, `/me/work`, fence, or atomic begin/submit. Perform
this sequence only under PM/human supervision:

1. Obtain one explicit task ID and authorization to execute it.
2. Read MCP task context or the explicitly authorized REST context. Confirm
   `planned`, ready, unclaimed, scheduled, leaf shape, satisfied dependencies,
   complete brief, and current version.
3. Claim the task with a deterministic idempotency key. Replace the cached task
   and version with the claim response.
4. Start one task-bound run with a deterministic idempotency key. When the
   start is refused with `legacy_run_start_disabled`, stop the sequence: the
   server allows the legacy run start only to agents with the `admin` scope.
   Report it to the PM, who arranges the atomic begin
   (`POST /api/agent/me/work/begin`) instead.
5. Patch only `status: active` with the current `expected_version` and a new
   deterministic idempotency key. Replace the cached version.
6. Execute, renew, and report. Replace the cached task/version after every
   claim or renewal response.
7. Before success, re-read context and append final evidence idempotently.
8. Finish the run as `succeeded`, patch only `active -> resolved` with the
   latest version, then release the claim. Re-read after every call.

These operations are not atomic. If any call succeeds and the next one fails or
times out ambiguously, stop and report the exact last confirmed state to the
PM. Do not compensate by guessing or starting another run.

On v0 failure or cancellation, append the outcome/blocker evidence, finish the
run as `failed` or `canceled`, release the claim, and leave status recovery to
the PM. If status is still `planned`, do not activate it merely to record a
failure. If status is `active`, do not force it back to `planned` or forward to
`resolved`.

## Build Deterministic Idempotency Keys

Use stable operation identity rather than a random value for retries. Examples:

```text
begin:<external-run-id>:<assignment-id>:<task-id>
renew:<external-run-id>:<task-id>:<renewal-sequence>
event:<external-run-id>:<task-id>:<event-sequence>
submit:<external-run-id>:<assignment-id>:<task-id>
fail:<external-run-id>:<assignment-id>:<task-id>
```

Create `external-run-id` once before the first begin attempt as a durable UUID
or equivalent collision-resistant execution identifier, persist it with the
assignment ID, and send it as `trace_id`. After restart, recover it from the
server-returned running run when that tuple is consistent; never mint a new ID
to bypass uncertainty about a prior request.

For v0 primitives use operation-specific keys such as `claim`, `run-start`,
`patch-active`, `evidence`, `patch-resolved`, and `release`. Reuse the same key
only for an identical request after a transient or ambiguous response. Use a
new key when the payload or intended operation changes.

Treat a same-key/different-request conflict as a defect or caller error; never
work around it by silently issuing random keys.
