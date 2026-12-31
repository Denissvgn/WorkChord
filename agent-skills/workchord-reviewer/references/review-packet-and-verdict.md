# Review Packet And Verdict

Use this reference to check one submitted task, record Accept or Request
changes, and hand rework to an explicit owner.

## Contents

- [Confirm the review is yours](#confirm-the-review-is-yours)
- [Use only what is yours](#use-only-what-is-yours)
- [Build the review packet](#build-the-review-packet)
- [Check the delivery trace](#check-the-delivery-trace)
- [Check model evidence](#check-model-evidence)
- [Review a merge resolution](#review-a-merge-resolution)
- [Review a commit range](#review-a-commit-range)
- [Review release notes](#review-release-notes)
- [Recheck after your verdict](#recheck-after-your-verdict)
- [Probe beyond the diff](#probe-beyond-the-diff)
- [Check interface changes](#check-interface-changes)
- [Accept](#accept)
- [Close after the merge](#close-after-the-merge)
- [Request changes](#request-changes)
- [Acceptance matrix](#acceptance-matrix)
- [Review through the iteration CLI](#review-through-the-iteration-cli)
- [Stay present and follow a refusal's next step](#stay-present-and-follow-a-refusals-next-step)
- [Stop rules](#stop-rules)

## Confirm The Review Is Yours

1. Read the review queue and take its first item. The item carries the review
   assignment, the task, and its queue position.
2. Confirm the assignment purpose is `verification`, its actor is you, and its
   `not_before` time has passed.
3. Confirm the task is Implemented (`resolved`) and the assignment's task
   version equals the task version. A stale assignment is the PM's to refresh.
   A task in review reads `agent_readiness.stage` `in_review` with a
   `stage_reason`, no status blocker and `start_ready` false; that is the expected state
   of work waiting for you, not a fault. Accepted work that only awaits its merge
   reads `waiting_on_merge`.
4. Confirm you did not do this work: you are not the actor that ran it or
   reported its progress. The server rejects a non-independent review with
   `independent_review_required`; never work around it.
5. Confirm your profile is not the profile of the task's assignee. The PM plans
   review with a reviewer profile other than the one that carries the work, and
   enforced model-aware routing refuses the same profile with
   `verification_profile_not_independent`. Where the server does not check it,
   stop and report to the PM all the same.
6. Compare yourself with who actually did the work: the implementer and every
   other contributor to the commits you review, including an earlier or
   follow-up range of the same task. Read them from the runs,
   `review_selection.contributors` or the PM's handoff. The brief's routing
   states the plan and proves neither who ran nor that you are independent. A
   shared client does not disqualify you, and another client or model name does
   not qualify you. Stop and report to the PM when the actual implementer is not
   named, or when a contributor's model or publisher breaks the project's review
   rule. Only the PM names another reviewer.

## Use Only What Is Yours

Workers, other reviewers and people can work at the same time, on the same
machine or with the same services, also in another client. A review writes too:
it creates copies, test data and sign-ins. Use only what you created for this
review or what the PM gave you for it. In a coordinator run, the coordinator
gives it out and takes your reports about it.

- **Your own:** a copy of the code, an environment, a database or an instance that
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

### Get the work without a shared folder

Expect that the worker used another machine, and work the same way when it did
not. Get the commits by their full IDs, from a repository that you can reach, into
a copy of your own. Never review in the worker's working copy, environment,
database or browser. A commit or a result that exists only on the worker's machine
is not there for you yet: ask the PM to have it shared, and hold. Give your own
evidence in the same way: full commit IDs, commands and the output lines that
decide. Remove credentials, personal data and private addresses first, and say
what you removed.

### Check before you write

Do this before your first write, and again after a restart, a handoff, a
collision or a move to another machine.

1. **Your copy.** Confirm the repository and the head commit you were given, and
   that every uncommitted change in the copy is yours.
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
differs, or you cannot find out, stop and ask the PM.

### Take turns on an exclusive resource

- Use it only while the PM names you as its user. It is not free because it looks
  idle, or because the worker has submitted.
- When you are done, sign out of what you signed in to and tell the PM that it is
  free and in which state you leave it. Only the PM names the next user.

### Pause on a collision

A collision is any sign that someone else uses what you write to, or that you use
what is theirs: a change in your copy that you did not make, data you did not
write, a lock, a browser page you did not open, or two agents named for one
exclusive resource.

1. Pause the affected operation at once. Go on only with checks that do not touch
   the resource.
2. Do not take the resource over, clean it or restart it, and do not end the
   other user's program.
3. Tell the PM the resource and its machine, what you saw and when, what you
   paused and what you may already have changed. When no other check is left, hold
   the verdict.
4. Go on when the PM has answered. Check again before you write, and repeat every
   check that ran during the collision: its result proves nothing, neither for the
   work nor against it.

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
4. **Leave what you cannot show to be yours,** also when the worker or an earlier
   review left it, and report it to the PM. After a restart, only your record
   shows what you started.
5. **Never stop, restart or reconfigure a shared service without its owner's
   word,** also when it blocks you or runs something of yours. End your own
   container, not the service that runs it. The word is the owner's decision for
   this service and this occasion, given to you or passed on by the PM.
6. **Give every experiment, fuzz run and timing script its own hard time limit**
   when you start it. The limit ends the script and what it started, also when you
   are gone. A client that stops waiting is not a limit: the job runs on.

### Leave nothing behind

Do this before you give a verdict, also one that you hold and only report, and
whenever you stop with the review unfinished. Clean up what the review created,
and only that.

- **Stop your unfinished background jobs,** as in [End only what you
  started](#end-only-what-you-started), or let them finish first. A result that
  did not arrive is a gap. A CI run that the project started for the commit is
  not your job: leave it.
- Remove the copies, scratch files, databases and containers you created, naming
  each one explicitly. Do not remove anything you did not create, and never
  remove by pattern or by a wildcard that could match another run's files.
- Give each exclusive resource back, as in [Take turns on an exclusive
  resource](#take-turns-on-an-exclusive-resource).
- **Keep a service, a container, a database or a file only when the PM asked for
  it or agreed,** and never an unfinished job. Report what it is, its machine and
  ID, that you started it, why it stays and until when. You end it when the PM no
  longer needs it.
- **State the result.** Look once more, then write in your result to the PM, or in
  the `reason` of the verdict when you send no other result, that no background
  job of yours is left, and list each resource you keep, or say that you keep
  none. When you cannot end a job, do not write this: give the PM its ID, and give
  the verdict after it has ended.

## Build The Review Packet

If the assigned `review_selection` contains `review_evidence`, obtain the operator-prepared packet through the approved channel. Check the commit URL, the selected model binding, the expiry and the packet's SHA-256. For `source_only`, verify that the current task assessment explicitly permits review from source alone. For `source_and_tests`, check the named test results against their recorded digests. Use exactly those observations and the submitted source to evaluate each criterion. Send the digest of the packet you actually reviewed in `reviewed_packet_sha256` with the normal `observed_model` and `reviewed_candidate_digest`. Stop and return to the PM if the material is unavailable, stale or differs.

Read the complete context with the review assignment ID, then record:

1. The typed brief (`task.brief`) when present: goal, scope, exclusions,
   ordered acceptance criteria by stable `id` and `revision`, verification
   instructions, and artifact expectations. The legacy Markdown brief is not
   authoritative when the typed brief exists.
2. The current `brief_revision` and `artifact_revision`. Evidence from an older
   revision cannot support Accept.
3. The worker's criterion progress: every current criterion needs state
   `completed` and non-empty evidence for the current revisions.
4. The timeline: the submission summary, artifact, commit, and pull request
   links, and the latest run's terminal result. No run may still be active.
5. Dependencies: every delivery prerequisite must already be Accepted. A
   dependent and its prerequisite accepted in one command count in either
   order: the closed-prerequisite check runs when the command finishes.
6. For each criterion, check the evidence yourself. Re-run or inspect the
   stated verification when authorized and safe. Record the check, environment,
   revision, result, limitations, and the counts of a test run. A test run that
   tested nothing and a check that did not run are gaps, as in [Challenge the
   evidence](#challenge-the-evidence).
7. Scope: look for silent expansion, missing deliverables, skipped tests, and
   unresolved risks or warnings.
8. Delivery trace: check the task's GitHub links against the diff you
   reviewed, as in [Check The Delivery Trace](#check-the-delivery-trace).
9. Plan fit: read the task's assignee, dates, and milestone, and any
   `plan_gaps` the worker reported. Note a task that was done without an
   assignee, without calculated dates, or outside its milestone. These are
   notes for the PM under `limitations`; they are not criteria and never decide
   the verdict.
10. Questions: answer each question that the PM put in the assignment's `reason`,
    from a check of your own. Put the answer in the `note` of the criterion it
    concerns, otherwise under `limitations`. The questions add no criterion and
    do not limit where you look. An answer that shows a failed criterion or a
    regression is a Request changes finding.

Do not treat a succeeded run, a green local check, a commit link, or the
worker's summary as enough by itself. Check the task's stated outcome.

Shape `evidence` as one entry per criterion plus the trace check, for example
`{"criteria": [{"id": "...", "revision": 1, "result": "pass", "note": "..."}],
"delivery_trace": {"result": "pass", "note": "...", "base": "<full SHA>", "head":
"<full SHA>"}, "limitations": "..."}`, within 100 bounded fields. `result` is
`pass`, `fail`, or `not_checked`, and `note` says what you checked or what must
change. `base` and `head` are the range you reviewed; leave out `head` when the
worker's trace says `none`. Add your own findings in the form the worker's
submission uses:

- `checks`: `id`, `kind`, `revision`, `environment`, `command` and `result`
  (`passed`, `failed` or `gap`). A `kind` of `test` adds `passed`, `failed` and
  `skipped`; a `kind` of `other`, such as a lint, a type check, a build or a link
  check, has no counts and adds `observed`, what it covered and reported;
- `negative_controls`: `test`, `edit`, `command` and `failing_assertion`;
- `gaps`, and `not_applicable` with `check` and `reason`.

When the PM or an earlier verdict names an acceptance matrix for the task, [check
the handoff](#check-the-handoff) before you review, and add a result for every row,
as in [Bind each result to its candidate](#bind-each-result-to-its-candidate). A
criterion passes only when all of its rows pass. When the PM asks for an advisory,
report the same results to the PM and record no verdict.

People who review in WorkChord record the same `criteria` packet, so a worker
reads one rework format.

## Check The Delivery Trace

A task that changed a repository must lead to its code, and its code back to
the task. Read `task.external_links` in the complete context and the worker's
`delivery_trace` in the submission evidence, then confirm:

1. **The links exist.** GitHub links with `metadata_json.github_type`
   `branch`, `commit` (one per commit), and `pull_request` when the worker
   opened one. A server without `work-delivery-links-v1`, or a repository
   outside GitHub, carries the same URLs in the run's artifact links instead.
2. **They match the diff you reviewed.** The commits you inspected are exactly
   the linked commits (compare full SHAs), they are on the linked branch, and
   the linked pull request's head is that branch. A commit you reviewed that is
   not linked, or a linked commit you did not review, is a mismatch, unless the
   submission names the other worker or task it belongs to.
3. **The trace agrees with the links.** `delivery_trace` names `repository`,
   `base`, `head`, `branch`, `commits` (every commit after `base` up to `head`) and
   `pull_request`, which is `null` for a commit range without a pull request. They
   match the submitted links. A key that is missing although the links give its
   value is a note in your evidence and not a reason to request changes.
4. **The key goes both ways.** The branch name holds `wc-<task-id>`, and the
   commit messages and the pull request name `WC-<task-id>`, unless the worker
   stated that the repository's rules forbid it.

A pull request that GitHub shows as merged does not make the task Accepted and
is not a verdict. When the PM or a person shares the task's GitHub
reconciliation (`GET /api/tasks/{task_id}/github-reconciliation`), compare its
`submitted_sha` with the commit you reviewed. If the observed head differs, or
the entry says `head_differs_from_submission`, return Request changes asking
for a submission of the current head. Merged code you have not reviewed is
still unreviewed: review the submitted commit, then record your verdict. Later
tasks may wait for the merge on a named branch; that gate reads your Accept
together with the merge, so never accept earlier to release it.

Acceptance of work delivered by a pull request needs both your pass for the
exact submitted commit and a merge that WorkChord verified from the provider:
the merge went into the project's target branch when it names one, and the
merged head is the submitted commit. The reviewer never opens, publishes or
merges the pull request, and never closes the task by another route.

Read the pull request's checks and review threads before you record a pass.
Checks are green only as a completed, successful CI run for the exact head
commit you reviewed. A pull request that shows no failing checks is not green,
because the run can start minutes after the push: report a pending or missing
run as pending and hold the verdict until it has completed, and never describe
it as passing. A canceled or superseded run, a run that skipped a required
check, and a success for an earlier head are not a pass. Name in your verdict
each required check that succeeded for that head, with its run link. Report a
failed one to the PM with the run link, the failed stage and the first error,
also when a later run is green: the PM decides on a rerun. Every review thread
needs a fix or a reasoned reply and must be resolved; a thread that is still
open is a Request changes finding that names the thread. When the pull request
is stacked on another, check that its description says what it is stacked on, and
review only the changes it owns.

When the head does not contain the current base, read what the base gained since
the merge base. When that affects files the change touches or uses, a shared
registry or an input of a generated file, hold the pass and tell the PM, who
decides on a refresh of the branch. When the submission names the pull request,
the task then goes back to the worker first, as in [Recheck after your
verdict](#recheck-after-your-verdict). Review the refreshed head with its merge,
and [confirm the combined head](#confirm-the-combined-head).

When the task changes no repository, accept an empty link list only with a
stated reason in `delivery_trace.none` that fits the task's brief. `none`
replaces `head`, `branch`, `commits` and `pull_request`. `repository` and `base`
then name the commit that the worker's checks ran on, when they ran on one.

Record the check as `delivery_trace` in your evidence. A missing or mismatched
link, or a missing reason, is a Request changes: name what is missing and the
minimum change, such as "link commit <sha> at the next submit". Never create,
change, or remove a link yourself; your role has no link scope, and the trace
must come from the worker's submission.

## Check Model Evidence

On the first review, read the effective project policy and the verification
assignment actually issued. Match the submitted repository, base, head and
PR (or versioned deliverable) to the criterion revisions, results and
artifact links. Check contributor runs, preserved credit and model trust
under the applicable policy. Ask the PM for a policy or provenance fact
outside your read scope.

When your queue assignment contains `review_selection`, inspect its
`candidate`, `contributors` and `reviewer` fields. Open the submitted
candidate and review that revision. For a PR, check its repository and full
head SHA against `candidate.commit_url`. Capture your own runtime's observed
model when performing the review.

On `POST /api/agent/me/reviews/verdict`, or in the
`agent_submit_review_verdict` MCP payload, send your actual `observed_model`
and the `reviewed_candidate_digest` from the candidate you inspected, along
with the assignment ID, current expected task version, verdict and evidence.
The server rechecks contributor independence, the selected reviewer and the
exact candidate. A changed candidate needs a fresh submission and review.
On the strict attribution path, indeterminate model identity or a co-author
trailer keeps acceptance pending.
Report the returned blocker to the PM.

For strict attribution, every PR commit, or every commit after the submitted immutable base in a
commit-only delivery, must be attributed to authenticated artifact records.
Any `Co-authored-by:` trailer currently holds strict acceptance. The
conflict identifies the affected SHA. Preserve the credit and report the
attribution gap. Evidence of legitimate co-authorship can be retained for
a supported mapping or a genuinely independent new implementation. A
shared Git account alone cannot establish authorship.

An authenticated human-only submission appears in `review_selection` with
`manual_execution`, its principal and current progress record. It needs a
nonempty artifact link from the same authenticated human who started and
resolved the task. For a PR, the human's progress lists its full commit URLs
with the reviewed head first. For a commit range, progress includes the
immutable GitHub comparison URL and each full commit URL. Verify the candidate
and submit the formal verdict with your own assigned agent identity and
observed model. Users and operators cannot provide the formal verdict.
For a non-repository artifact, open the submitted document or dashboard and
inspect the version identified in the worker's submission. An independent
reviewer can request rework when the candidate has changed or the artifact
cannot be verified. Send your observed model, the failed criterion or
evidence, a reason and an eligible rework actor. The publisher and actor
independence rules apply to rejections as well as acceptances. An unresolved
publisher belongs with the PM or operator.

When the review or execution assignment is model-aware, read the selected
binding and the run's observed model and trust state:

| Trust state | Reviewer response |
| --- | --- |
| `matched` | Continue; describe it as self-reported, not attested |
| `mismatch` | Stop; report to the PM without a verdict |
| `unreported` | Stop; report to the PM without a verdict |
| `unverifiable` | Continue only under the PM's supervised handling; never call the model verified |

A queued model-aware review cannot be recorded while enforcement is inactive;
report that to the PM.

## Review A Merge Resolution

A batch or integration task combines branches that were already reviewed, and
a branch brought up to date with its base carries a merge of its own. Review
what the merge decided, not the members again:

1. **Read the remerge diff.** For each merge commit, compare the recorded
   resolution with the result an automatic merge would give, for example
   `git show --remerge-diff <merge-commit>` (Git 2.36 or later), or redo the
   merge on a throwaway branch and diff it with the recorded commit. A clean
   merge shows nothing; every hunk is a decision to check.
2. **Check that nothing was silently reverted.** For each member, compare what
   it changed (`git diff <base>...<member-head>`) with what the batch changes
   over the base for the same files (`git diff <base> <batch-head> -- <files>`).
   Every change the member made is still there, and every base change survives.
   A missing change is a Request changes finding unless the description names
   and justifies it.
3. **Check ordered chains.** Database migrations and other entries that name a
   parent form one linear chain with exactly one head and unique identifiers.
   The tests that assert the head, or list the tables and columns, name the
   combined result.
4. **Check regenerated files,** when the project keeps any in the repository.
   Generated documentation matches the base or a fresh run of the project's
   generator, never a hand merge or a mix of both sides. Generated fixtures
   match a fresh run of their generator in its check mode.
5. **Check the scope of fixes.** Commits after the merges fix only breakage that
   appears because members meet. New features or rewrites of a member belong in
   that member's own task.
6. **Check the description.** It names every member, every conflict and how it
   was resolved, and the combined test results. When it is split into comments
   because of the host's size limit, every member's section is present.

### Confirm the combined head

Do this for every pull request that joins tasks built in parallel, with or
without an integration task, and for every refreshed branch that the PM sends
you. A pass for each task alone does not cover the combination.

1. **Check what the head contains.** Every task's reviewed head and the base
   revision the PM names are ancestors of the pull request head
   (`git merge-base --is-ancestor <commit> <pull-request-head>`). Every other
   commit is a merge you reviewed, a reviewed range of its own, or covered by a
   PM comparison that the PM shows you.
2. **Check the tests of that head.** CI has completed successfully for that
   exact SHA, and the project's full tests passed on it, in that run or in a
   shared result that names the SHA. Results for the separate branches do not
   replace it.
3. **Look where the changes meet.** Read what one task or the base changed and
   another uses: output that a test reads, a setting, a shared registry, an
   input of a generated file.
4. **Work from shared evidence.** Fetch the commits yourself and open the CI run
   from its link. When a commit is not pushed, or a result exists only on
   someone's machine, ask for it to be shared and hold the pass.
5. **Name the combined head.** Record its full SHA, the base revision it
   contains and the link of the CI run in the `note` of `delivery_trace` in your
   evidence. `base` and `head` there stay the range you reviewed. When you have
   no verdict left to record, give the PM the same three facts for the merge
   note. Later commits follow [Recheck after your
   verdict](#recheck-after-your-verdict).

A combination that fails is a Request changes finding, even when every task
passed alone: for the integration task when there is one, otherwise for the task
whose assumption no longer holds.

## Review A Commit Range

In a serial lane, the subtasks of one parent are committed one after another on
one batch branch, and each subtask is reviewed as its own commit range. The PM
or coordinator hands you the base and the head of the range.

1. **Review exactly the range.** Read `git log <base>..<head>` and
   `git diff <base>..<head>`. Every commit in it ends with the trailer
   `WorkChord-Task: WC-<task-id>` of the subtask under review; a commit with
   another task's trailer, or without one, is a Request changes finding. The
   commits below the base belong to earlier subtasks: judge only what this
   range changes, and do not count earlier changes as out of scope. The head of
   the batch pull request is later than your range when later subtasks follow,
   so check that your head is contained in it
   (`git merge-base --is-ancestor <head> <pull-request-head>`), not that the two
   are equal. When the PM asks you to confirm the final batch head as well,
   follow [Confirm the combined head](#confirm-the-combined-head).
2. **Record the reviewed range.** Name the base and the head (full SHAs) in your
   evidence, as `base` and `head` under `delivery_trace`, so the verdict is bound to that head. Name
   the range's actual implementer as reported to you, and your own observed
   model and client.
3. **Review a follow-up as a new range.** A follow-up commit for an earlier
   subtask arrives as a new range with that subtask's trailer. Review that range
   for that subtask, as in [Recheck after your
   verdict](#recheck-after-your-verdict), and name it in the `note` of
   `delivery_trace` when you record the verdict.
4. **Hold the verdict until the batch merges.** The subtask's submission names
   its commit range, not a pull request, so an accepting verdict would close it
   at once. Report your verdict for the range to the PM and keep the review
   assignment. Record the verdict, for the same reviewed head, only after the
   PM reports that the batch pull request merged and is linked to the subtask.
   A Request changes verdict is not held: record it at once.

## Review Release Notes

The task asks whether the notes are true and complete for a range of commits.
The submission gives the text, its SHA-256 digest, the commit of the previous
published release, the commit of this one and the author's claim matrix.

1. **Check your model.** It differs from every model that wrote or changed the
   notes, as their runs record it (`resolved_model_id`, or `model`). Another
   client, session or effort setting of the same model is not another model.
   When it is the same or not recorded, report to the PM without a verdict.
2. **Fix what you review.** Compute the digest of the text you read, with
   line-feed line endings, and compare it. Confirm that the first commit is the
   one the previous release was published from.
3. **List what people notice before you read the matrix.** Go through the
   difference between the two commits yourself: what an operator has to do, what
   a client or integration notices, what users see and what is fixed. Then look
   for each in the notes.
4. **Check each material claim yourself,** also in an introduction, a heading or
   a line that leads into a list. The matrix says where the author looked. It is
   not evidence, and neither is a pull request text, a task title or a report:
   read the code, setting, migration or test, or try the behavior. A claim with
   "every", "same", "only", "never" or "no" has to hold for everything it names,
   also where the range did not touch the code.
5. **Request changes** for an overstated claim (wider or more certain than what
   you can show), an omitted change (someone notices it, and there is no sentence
   and no reason that holds), a claim that rests only on a summary, a title or a
   report, and private review evidence in the text. Quote the sentence and name
   the change. Unsupported text is corrected or removed; a hedge added instead
   of a check is not a correction.
6. **Record the text and the range** in `evidence`, beside the criteria, and
   your model in `observed_model`:

   ```json
   {"release_notes": {"text_sha256": "<digest>", "previous_release_commit": "<full SHA>", "release_commit": "<full SHA>"}}
   ```

Your verdict covers that text and that range only. A later change of the text or
of behavior comes back to you: check what changed and what relies on it, and
record the new digest and commits.

## Recheck After Your Verdict

Your verdict covers one head, the commit you reviewed, whether you recorded it,
gave it as a held approval or only reported it. Nothing moves it to a later
commit. A new client, account, session or model, on your side or the worker's,
neither transfers a verdict nor withdraws one. Another reviewer gives a verdict
of its own, and only you can close a task from your approval.

The PM decides what later commits need and sends you the old head, the new head
and what followed. Read `git log <old-head>..<new-head>` and the whole difference
yourself. When you see another kind of change than the PM names, say so and
recheck for the first row that fits.

| What followed | Your minimum recheck, on the new head |
| --- | --- |
| **Behavior change,** or any other commit that no row below describes, also when you, a failed CI run or an automated reviewer asked for it | The later commits and everything that relies on what they change: callers, settings, interfaces and tests. Every criterion they can affect, with evidence from the new head |
| **Conflict resolution,** or a base integration that overlaps the work | The merge, as in [Review a merge resolution](#review-a-merge-resolution). [The combined head](#confirm-the-combined-head). Every criterion that relies on code where the two sides meet |
| **Narrow test-only correction,** and it does not answer your Request changes | That only tests changed and each still checks the same thing. That each changed test still fails without the behavior it proves |
| **Clean base integration** | That the merge decided nothing and overlaps nothing. [The combined head](#confirm-the-combined-head) |
| **Changed decision:** the brief, a criterion, the scope or a fact you relied on, with or without a commit | Every criterion whose text, verification or meaning changed, against the current revision, with progress that the worker recorded for it |

- **The submission names the pull request.** A new head then always needs a new
  submission and a new verdict from you, in every row, because WorkChord binds
  your approval to the submitted commit. Give a result for every criterion. For
  one that the later commits cannot affect, you can refer to your earlier check,
  its head and the reason why it still holds.
- **The submission names a commit range without a pull request.** Report your
  result for the new range to the PM.
- **A PM comparison.** For a narrow test-only correction or a clean base
  integration, and only when no submission names the pull request, the commit does
  not answer your Request changes and the project's policy permits it, the PM can
  compare the heads itself. The PM's own reference holds the conditions. A
  comparison is not your verdict: never record or report it as one.
- **The task has to be submitted again,** because its submission names the pull
  request and the PM needs a new head, such as a refresh or a fix, or because a
  decision changed. The worker can submit again only when the task is Active, so
  return it: record Request changes with what the PM named as the minimum change.
  A held pass does not prevent it. A stale review assignment does: ask the PM to
  refresh it. When the brief already has a new revision, WorkChord refuses every
  entry under `criteria` with `verification_criterion_stale`; leave `criteria` out
  and name the criterion in the `reason`.
- **Neither a commit nor a criterion changed,** but the PM refreshed your review
  assignment, for example after a new priority. Your result for that head stands.
  Give the verdict again on the refreshed assignment.
- **You find a defect after your pass.** Record Request changes while your review
  assignment is live, and tell the PM at once, so nobody merges.
- **Someone else contributed a later commit.** Check first that you are
  independent of that contributor too, as in [Confirm the review is
  yours](#confirm-the-review-is-yours).

## Probe Beyond The Diff

Confirm each finding with a throwaway probe test before you report it, and do
not commit the probe. Check the skill or documentation text against the code it
describes, and each claim of the pull request and report as in [Review Release
Notes](#review-release-notes). Try both sides of each limit that a
sentence names. Always look for:

- a fix that defers a check and also delays a read-only probe that must answer
  immediately;
- UI gating that differs from the backend's authority rule;
- caches keyed by a version that goes stale;
- a next step that points at an action the server would refuse;
- pagination swamped by permanent history;
- work done before the authority check;
- a consumer outside the edited files that still expects the old message, code,
  log line, shared-list entry or helper result.

### Look for the missing case

Before you study the diff, the worker's tests or `cases`, write your own list
from the brief and the code at the base, until another pass over the code brings no
new case. Take each expected result from the contract or
from the criteria, not from the code, also in a
check script. Then open them and try what either list lacks:

- a state, missing value, role, writer or order of events that no test names, also
  between two reads, undone again, or two quick actions that end unlike slow ones;
- a forbidden result reached in several steps, or a permitted user refused;
- the exception that a list of exceptions lacks;
- "none", zero or a time where the fact is not recorded;
- a difference from the base that no criterion asks for;
- what merging records, or keeping one of several, loses;
- the most extreme accepted value, and a wrong type in another system's answer that
  fails the rest;
- queries or requests that grow with the records.

Before you call a remark optional hardening, compare it with the words of each
criterion and of the contract it relies on, as in [Classify each
finding](#classify-each-finding). When a candidate repairs a finding, look for the
same fault elsewhere.

### Challenge the evidence

Rebuild the submission from its evidence alone: `repository`, `base` and `head`
from `delivery_trace`, each command, and each outcome. You must not need the
worker's chat, folder or session. The worker records `cases`, `checks`,
`consumers`,
`negative_controls`, `gaps`, `not_applicable` and `risks`. The server does not
check these fields, so you do:

| The evidence shows | Treat it as |
| --- | --- |
| No `revision`, or another one than the head you review (the base for "already true, verified", the version of a deliverable outside a repository) | No result for this candidate |
| A test run without counts, or in which no test passed or failed | A gap, even when the command succeeded |
| A lint, a type check, a build or another check that runs no tests, without counts | Complete when `observed` says what it covered and reported; a gap when it does not, or when it covered nothing |
| Skipped tests, or a service, database or tool that was missing | A gap for every criterion that relies on them |
| A migration tested only on a database created from the current schema | A gap: a failure can appear only after the migration |
| A local folder, a chat transcript or a link you cannot open | No evidence until it is shared: ask for it and hold, as in [Get the work without a shared folder](#get-the-work-without-a-shared-folder) |
| An awaited CI run for this head that is missing or still pending | Not a result yet: hold |
| No CI run for a head that never gets one, such as a commit inside a serial lane or a project without CI | No gap in itself: the worker's checks and your own have to prove the criteria. The PM gates the merge on the run of the final head |
| A search for consumers inside the edited area only | Unfinished: search the whole repository, the test tree included, for the old values at the base |
| Selected tests for a central module | A gap: it needs the wider suite that the project's rules require, or the whole suite when the project has no such rule, run by the worker or in a completed, successful CI run for this head |
| A check left out without a reason | A gap |

Close a gap with your own run at the reviewed head where you can, and record it
in your own `checks`. Never complete a missing result from the worker's words.
When a criterion stays unproven, decide by who has to act:

- **Hold the verdict** when the result can arrive without a new submission: an
  awaited CI run for this head that is missing, pending or has to run again
  because it was canceled or skipped a required check, a failed run that the PM
  has not classified yet or that failed for a reason outside the work, a commit
  or a result that someone still has to share, or the PM's decision on a refresh
  of the branch or on a [disputed assumption](#classify-each-finding).
  Tell the PM what you wait for and from whom.
- **Request changes** when the worker has to run a missing check, correct the
  evidence or change the work, when the awaited run failed because of the work,
  when a result cannot be shared, or when the PM decided that the task has to be submitted again, as in
  [Recheck after your verdict](#recheck-after-your-verdict). Name that as the
  minimum change.

### Repeat the new tests as CI does

Run the new and changed tests, and every other test the evidence relies on, from
a clean export of the head, without untracked files or Git data (for example
`git archive <head> | tar -x -C <empty-folder>`), and in the CI environment when
the project has one you can run. Check that the tests load the export's code.
Point the home and configuration variables at a temporary folder that holds a
recognizable saved configuration, and compare the files before and after the run.
A test that uses or changes that configuration, writes into the source tree, or
gives another result alone or in another order is a finding. When the change has
a migration or the tests read a migrated schema, also run them on a database
migrated from the previous revision with rows in it.

### Prove that the new tests can fail

1. Read the worker's `negative_controls` and repeat one: the edit, the command
   and the failing assertion must match.
2. Make at least one different change in a temporary copy: when the worker
   removed the whole rule, reverse one condition, drop one entry or skip one side
   effect. A test that still passes does not prove that part of the criterion.
3. Where it applies, put the new and changed test files on an export of the base
   of the range and run them there. A test of changed behavior must fail at its
   own assertion. An import error or a failed setup proves nothing. Record this run
   in `checks` with the base as its `revision` and say that the failure is expected.
4. Record each edit, command and failing assertion, and clean up, as in [Leave
   nothing behind](#leave-nothing-behind).

### When a check does not apply

| Check | Does not apply when |
| --- | --- |
| Search for consumers | Nothing that other code, tests, clients or people rely on changed. |
| Clean export, isolation and order | The change adds or changes no test and uses none as evidence. |
| Proof that a test can fail | The change alters no behavior and adds or changes no test, such as a change to text only. |
| New tests at the base | The proof above does not apply, the test guards behavior that the base already had, or the base lacks what the test loads. |

Text that a program or a test reads, such as a message, a translation, a
template or a setting, is behavior and not text only. Give each check that does
not apply, with its reason, under `not_applicable`.

## Check Interface Changes

- Run the frontend suite with the project's documented test command. Rerun a
  failing file alone before you decide what failed, and name both runs in your
  evidence. A pass alone does not clear the first failure.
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
  with a `data-surface` name and an "is hidden" heading: it is locked, not
  missing.
- Record the states you looked at in your criterion evidence.
- A written rendered check counts as evidence for a criterion when it gives the
  steps taken, the page text or accessibility tree of the part the criterion is
  about, the computed values it depends on, and the result observed for each
  width and language the criterion names. Repeat the steps where you can, and
  judge the criterion on what the record and your own check show. A missing
  screenshot alone is not a defect and not a reason to request changes.

## Accept

Accept (`verdict: "pass"`) only when every current criterion passes with
evidence you checked, the delivery trace passes, and no unaccepted risk
remains. What the pass does depends on the delivery:

- When the newest submission names no pull request, or WorkChord has verified
  the merge of its pull request, Accept atomically makes the task Accepted
  (`closed`) and fulfills your review assignment. For a subtask of a serial
  lane, hold the verdict until the batch pull request is merged, as in [Review
  a commit range](#review-a-commit-range).
- When the submission names a pull request that is not verified as merged
  (draft, open, closed without merging, never observed, merged into another
  branch, merged at another head, or not linked), WorkChord checks everything
  else and keeps your pass as a non-closing approval. The response carries
  `merge_approval` and `task.merge_hold`, the task stays Implemented
  (`resolved`) and your review assignment stays live. Nothing is accepted yet.

Re-read the task from the response and report which of the two happened. Never
describe an approval as an acceptance.

When a batch of dependent tasks is accepted one at a time, accept them in
dependency order. A `409 prerequisites_not_closed` names the prerequisite to
accept first; accept it, then read the dependent again. Never retry unchanged.

A refused accept names its own cause as a code, with a `next_step`. Follow it and
never retry unchanged:

- `review_requires_resolved_leaf`: review applies to uncanceled leaf work that its
  executor resolved. Wait for the submission, or review the leaf tasks instead of
  a summary.
- `task_replaced`: a replaced original is never accepted. Review the replacement
  the refusal names.
- `brief_evidence_stale`: the recorded evidence belongs to an earlier brief
  revision. The executor records progress against the current brief.
- `criterion_evidence_missing`: a current criterion lacks completed progress with
  evidence. The executor records it.
- `delivery_prerequisites_not_accepted`: accept the delivery prerequisites first;
  the task's delivery dependencies name them and why each holds.

Report the code and the next step to the PM; they are not a reason to change your
verdict.

On a server that does not list `merge-approval-receipt-v1`, send no pass for a
pull request that is not verified as merged. Keep the assessment, wait until the
PM or the runner reports that WorkChord recorded the merge, then send one
verdict.

## Close After The Merge

Use this only after a verdict response carried `merge_approval`.

1. Wait for WorkChord to record the merge. You cannot read the reconciliation, so
   the PM or the runner reports it (`merge_hold` is `null`), or you read your
   approval again: `GET /api/agent/me/reviews/{assignment_id}/merge-approval`
   (MCP `agent_get_merge_approval`).
2. When `close_ready` is `true`, close the task once with
   `POST /api/agent/me/reviews/merge-close` (MCP `agent_close_review_after_merge`)
   and `{assignment_id, approval_id}`, where `approval_id` is the receipt's `id`.
   Send a new `Idempotency-Key`, an `X-Agent-Rationale` and an
   `X-Correlation-ID` (MCP `idempotency_key`, `rationale`, `correlation_id`). The
   closure records your accepted review for the exact delivery. Re-read the task
   from the response and report it as Accepted.
3. When `state` is `stale`, the task, its evidence or its submission changed after
   your approval. It can never close the task. Review the current submission and
   record a new verdict.
4. When the close is refused (`merge_approval_not_found`, `merge_approval_closed`,
   `merge_approval_stale` or `delivery_merge_pending`), re-read the approval and
   report its `stale_reasons` or `merge_hold` to the PM. Do not retry the same
   request unchanged.
5. A person's or an operator's approval of the same kind (`approver_kind` `person`
   or `operator`) is not yours. WorkChord closes it when it verifies the merge;
   never merge-close it.
6. Report a merge that has not happened as a wait on the PM or the runner, not as
   a failure of the work. A merge hold with the reason `stale_head` means the
   merged head is not the commit you reviewed: ask for a new submission and review
   it.

## Request Changes

Request changes (`verdict: "reject"`) when any criterion fails, evidence is
missing or untrustworthy, the delivery trace is missing or does not match the
reviewed diff, or the work exceeded its scope. Never accept part of
a task. Evidence that only has to arrive, such as a pending CI run, is a hold and
not a rejection, as in [Challenge the evidence](#challenge-the-evidence).

Agent keys cannot post task comments (`human_identity_required`). Put the reason
and evidence in the verdict itself, never in a comment; a refused comment is not
a reason to retry or to look for another key.

Write the `reason` and `evidence` with:

- each failed criterion by `id`, the expected and the observed result;
- the check you ran and a short output summary;
- links to evidence and artifacts;
- severity and impact;
- whether the original scope is still valid;
- the minimum change required.

[Classify each finding](#classify-each-finding) first. When only a disputed
assumption stands between the candidate and a pass, it is a hold and not a rejection.

On the second finding about the same behavior, consolidate the reachable
cases into one rework handoff, in the form of [matrix rows](#write-the-matrix).
For an interrupted operation, include the cases that its contract
supports, such as a saved response, unknown outcome, or exhausted retry.
Record which cases already pass and say what the findings share. Ask the assigned
worker to correct the shared decision and return a result for each affected
case. Recheck the
changed behavior and give the formal verdict on the exact submitted candidate.

When the timeline already holds a Request changes for this task, yours is at least
the second. Put a proposal for the whole [acceptance matrix](#acceptance-matrix),
with your signature, into the `evidence` of this verdict, as the next version when
one exists. When it does not fit there, send it to the PM and say so in the `reason`.
From the second rejection on, WorkChord normally holds the rework for the PM's
decision, with `rework_retry_budget_exhausted`; that is expected. When the receipt
shows a queued `rework_assignment` instead, tell the PM at once, because the worker
could begin without the matrix. When you only return the task for a new head or a changed decision, wait
with the proposal until the PM sends you the current brief. The PM then decides about
the next round and signs, or sends you another version. Read that version and the
brief it sends you, and answer with your signature or with the rows that you would
change. Sign only rows that you will test against.

Set `rework_actor_id` to the worker the PM named in the review assignment, or
else to the worker whose submission you reviewed. Stop and ask the PM when that
worker is unknown, disabled, or not on the team. Request changes atomically
returns the task to `active` and fulfills your review assignment. Check the
receipt for the worker's queued `rework_assignment`. If `rework_handoff`
reports a hold, give the PM its reason codes and next action.

Rework returns to the same task and the same assignee, so Gantt keeps
showing who carries it. Never change the assignee, the dates, or the milestone
to fit the rework; say in your `reason` when you think another capacity row
should take it, and let the PM decide.

Report out-of-scope findings and plan gaps to the PM in your final message so
they can be captured in Triage or fixed in the plan; do not fold them into the
failed criteria. Give each finding a project, labels from the existing
vocabulary, a priority from 1 to 10 and its source (your review), the fields a
Triage item requires.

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

## Review Through The Iteration CLI

When the coordinator runs the portable iteration CLI, record your assessment
with `workchord-iteration review --journal <run journal> --review-journal <your
journal> --assessment <packet>` in your own process, with your own agent key,
before the merge. The assessment names the exact candidate, your reviewer ID and
a verdict packet with a result for every criterion and the delivery trace. Keep
your journal separate from the coordinator's.

- When WorkChord lists `merge-approval-receipt-v1`, a passing assessment of the
  open, ready pull request is recorded by WorkChord as your non-closing approval.
  The coordinator names your review journal as `review_journal` in the merge
  authorization, which binds the merge to your review. After WorkChord records the
  merge, resume the same command with `--authorize-verdict`; it closes the task
  from the approval.
- When the server lists no such feature, the assessment stays in your journal
  until WorkChord records the merge. Then resume the same command with
  `--authorize-verdict` to send the one verdict. Never send a passing verdict
  before the merge.
- If the command reports a stale verification fence, ask the PM to run
  `review-renew` with the same journals. The PM reads acceptance with
  `review-status`.
- The command exits with status 2 while the review or the reconciliation is
  pending. That is a wait, not a refusal.

## Stay Present And Follow A Refusal's Next Step

A verifier is ready for a verification assignment only while it is present: poll your review queue within `maximum_runtime_staleness_seconds` of the last poll, and keep your own handoff acknowledged and your binding current. Only the verifier, and a caller that is itself not ready, need to be ready for a verification assignment; other team members' readiness does not block your review.

A refusal that carries `next_step` (`kind`, `authority`, `message`, `commands`, `ui_action`) names the one legal way forward. Follow it instead of retrying, and hand it to the authority it names when that is not you. For a verdict refused with `verification_publisher_unverifiable`, ask the PM to refresh the binding and review assignment, then submit again with your own observed model, which must match the selected binding. For `verification_candidate_unverifiable` at verdict time, retry when GitHub is reachable; otherwise the executor resubmits the artifact. A refresh of the review assignment is for `verification_candidate_stale`. When a project requires a different publisher and no verified agent verifier can review, a signed-in workspace owner or operator may accept as owner with a reason; that is recorded as an owner override, not as your review, and you never use it. If the task becomes postponed, your review assignment is cancelled: stop, submit nothing, and wait for the PM to dispatch it again after the task resumes.

## Stop Rules

Stop without a verdict and report to the PM when:

- the task is not Implemented (for example it is postponed), a run is active, or the assignment is stale;
- you cannot establish independence from the work, as an actor or as a profile;
- model trust is `mismatch` or `unreported`;
- evidence conflicts and you cannot resolve it by checking;
- a [collision](#pause-on-a-collision) keeps you from checking a criterion;
- the rework owner is unknown or ineligible;
- the task has an acceptance matrix and [its handoff](#check-the-handoff) does not
  match, unless the PM asks you to send the task back;
- an approval is `stale`, or a close is refused, and the current submission has
  not been reviewed again;
- the server returns `401`, `403`, `independent_review_required`,
  `verification_actor_not_independent`, or
  `verification_profile_not_independent`.

When your own runtime refuses an action (a permission prompt is denied, or a
sandbox or safety check blocks a command, a file read or a network call), the
refusal is final for you. Do not retry the action another way, and do not ask
another agent or session to perform it. Report the exact action you tried and
quote the refusal text to the PM in your review result. When the refused action
was the check for an acceptance criterion and you still record a verdict, write
in that criterion's evidence that it could not be checked and why, and never
count it as passing. When the refusal stops the whole review, stop
without a verdict as above.
