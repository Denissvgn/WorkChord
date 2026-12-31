# Task Context And Scope

Use this reference before beginning, after any conflict, and before terminal
submission.

## Validate The Complete Context

Re-fetch the selected task and timeline. Compare them with the work decision.
Require:

- exact execution assignment, actor, purpose, queue class, and assignment state;
- task ID, current version, `planned` or valid rework/recovery `active` status,
  iteration, project, milestone, assignee, priority, and schedule;
- parent chain and confirmation that the task is an executable leaf;
- every dependency ID, state, and satisfaction rule;
- readiness result with stable blocker/warning codes;
- current claim owner, claim expiry/fence summary, and run summary;
- reviewer/verifier, expected evidence, source links, and relevant timeline
  decisions.

Stop when the task and decision disagree. Never repair the disagreement by
editing planning fields.

## Require An Executable Brief

Use `context.task.brief` whenever it exists (`brief_source: canonical`). Its
`goal`, `context`, `scope`, `exclusions`, `artifact_expectations`, `verification`,
and ordered `acceptance_criteria` are authoritative. `task_brief` is a legacy
Markdown projection; it can disagree with the canonical brief. Use it only
when the typed brief is absent. Never derive criterion identities from text,
checkboxes, list positions, or the legacy description.

Retain each criterion's exact `id`, `revision`, `text`, and `verification`,
along with `task.version`, `brief_revision`, and `artifact_revision`. Treat
`task.progress` as current execution evidence only when its revision bindings
match the current brief and artifact. Historical progress is evidence of an
earlier attempt, not proof that the current criteria are complete.

Require these sections or equivalent typed fields:

| Section (typed field) | Worker question |
| --- | --- |
| Goal (`goal`) | What observable outcome must exist, and why? |
| Context (`context`) | Which files, records, decisions, and evidence apply? |
| Scope (`scope`) | What changes or investigation belong here? |
| Out of scope (`exclusions`) | Which adjacent work must be reported instead? |
| Constraints and risks (headed paragraph in `context`) | Which compatibility, security, migration, rollout, timing, or access limits apply? |
| Expected artifacts (`artifact_expectations`) | Which files, records, artifacts, or decisions must exist? |
| Acceptance criteria (`acceptance_criteria`) | Which independently checkable statements define success, and how is each checked? |
| Verification approach (`verification`) | Which commands, checks, reviewer steps, and evidence are required? |
| Dependencies and inputs (dependency links and `context`) | Which predecessor states or external inputs are required? |
| Handoff and escalation (headed paragraph in `context`; `brief.routing` when present) | Who reviews, and what requires PM/human input? Read the first rung, escalation ladder and reviewer from `brief.routing` when it is present; the Routing section of the description is rendered from it. |

Do not begin if an omission can change implementation scope, safety, or the
meaning of success. Emit or return exact missing-context reasons and request PM
clarification. Description length, labels, and capability matches alone do not
make a task executable.

## Respect Readiness

Require `start_ready` for normal autonomous work. Confirm that:

- the definition remains complete;
- scheduled dates exist, and `not_before` and any earliest-start date are due
  according to server time;
- hard dependencies satisfy the advertised policy;
- the task is not deferred;
- this actor has the queued execution assignment;
- no foreign live claim/run exists.

A prerequisite that is accepted and awaiting its merge (an agent reviewer's
non-closing approval of its current candidate) satisfies a hard dependency for
the start, including a delivery prerequisite without a target branch. Branch
from the prerequisite's approved head. A person's or an operator's approval
(`merge_approval.approver_kind` is `person` or `operator`) does not: the task
starts once the merge is verified and the prerequisite is closed. The start is recorded, and your task is
accepted only after every prerequisite closed. When the board shows
"Prerequisite acceptance changed", the approval you started on was withdrawn or
replaced: rebase on the prerequisite's current candidate before you submit.
Iterations that require merged prerequisites still wait for the merge.

The readiness block names the stage of work that is past planning. `stage` is
`planned`, `active`, `in_review`, `waiting_on_merge`, `done`, `canceled` or
`postponed`. For `active`, `in_review`, `waiting_on_merge`, `done` and
`canceled`, `stage_reason` says where the task is, the `status` criterion adds no blocker and
`start_ready` stays `false`. A short or empty `blocker_codes` never permits a start; only
`start_ready` and the work decision do.

When the complete context reports `started: true`, your accepted assignment's run is already active. Its selection and claim gates were settled when you began, so `start_ready` is `false` and the blocker list shows only drift that stops the run (`task_deferred`, `assignment_task_version_stale`). Do not begin again. Continue the run: renew, record evidence, and submit. `started` changes only what the context displays; begin, renew, and submit gates are unchanged.

For assigned rework or recovery, require an `active` task with rejection or
recovery evidence, no current execution owner, and a fresh exact assignment.
Do not force it through the normal planned-ready list. Read the latest review's
`criteria` packet, whether an agent reviewer or a person wrote it: each entry
names a criterion `id` and `revision`, a `result` of `pass`, `fail`, or
`not_checked`, and a `note`. Fix every `fail`, and check `not_checked` criteria
again before you submit. Before you repair a finding, look for every other place
of the same kind, and repair or report each.

When the timeline holds two or more Request changes for the task, it comes back with
an acceptance matrix that the PM and the reviewer signed. Read it from the `reason` of
your assignment, or from the `evidence` of the verdict that the `reason` names; under
a supervising coordinator, from its handoff. [Check the handoff](#check-the-handoff)
before you begin. When something does not match, start nothing and tell the PM which
mismatch it is and who must act. Never sign for the PM or the reviewer, and never
change a row. When a row looks wrong, or you find a case that no row covers, report it
to the PM before you build on it.

When the work decision is `wait`, read its blocker codes before you report:

| Blocker code | Means | Your action |
| --- | --- | --- |
| `schedule_missing` | The task has no calculated dates, usually because it has no assignee or no effort. | Start nothing. Report the code and the task to the PM. |
| `not_before_future` | The assignment's not-before time has not arrived. | Wait until that time. |
| `min_start_future` | The task has an earliest-start date that has not arrived. | Wait until that date. |
| `iteration_not_started` | The iteration has not begun. | Wait; report it when you have no other work. |
| `dependency_<id>_unresolved` | A predecessor is not Implemented yet. | Wait; never start the predecessor yourself. |
| `assignment_task_version_stale` | The task changed after it was assigned to you. | Start nothing. Report the code to the PM, who assigns it again. |
| `owner_approval_required` | A prerequisite's brief waits for the owner's approval, and none is recorded. Only the PM or an operator records it. | Start nothing and do not work around it. Report the code and the task to the PM. |
| `scheduled_start_future` | An older server holds the task until its calculated start date. | Start nothing. Wait; report it when you have no other work. |

Never ask for dates to be written by hand and never write them.

When the server advertises `schedule-follows-actuals-v1`, the decision is
`start_assigned` as soon as the task's dependencies are done, even when its
calculated start date is later than today. Begin it. The server sets its start
date to today and moves the planned work behind it; when you submit, it sets
the end date to today and moves the next work up. The dates you read in the
complete context before you begin can therefore differ from the dates in the
begin receipt. Use the receipt.

## Report Plan Gaps Without Repairing Them

A task that reaches you should already be fully planned. Read these values from
the complete context and compare them with your own profile binding from the
capability response:

| Read | A complete plan shows | Gap to report |
| --- | --- | --- |
| `task.assignee` | The capacity row of your own profile | No assignee, or a row of another profile |
| `assignment.team_member_id` | The same row as the task's assignee | A different row, or none |
| `task.start_date`, `task.end_date` | Calculated dates | Missing dates on work the server let you begin, such as rework |
| `assignment.reviewer_profile_id` | A profile other than yours | None, or your own profile |
| `task.milestone` | The milestone the task belongs to, when its project has milestones | None while sibling tasks have one |

The work decision stays authoritative. A gap in this table is not a reason to
refuse `start_assigned` or `resume`, and it is never yours to repair.

1. Begin or resume as the decision says.
2. Report every gap once, in your first `agent.checkpoint` task event of the
   run. Add a `plan_gaps` list to its payload, one short sentence per gap, for
   example "Task has no assignee; I am working on it as agent 12."
3. Do not repeat the report on later events, and do not mark the task Blocked
   for a plan gap.
4. Name the same gaps in your submit summary when they still hold, so the
   reviewer and the PM see them beside the evidence.

Report as a blocker, not as a plan gap, anything that changes scope, safety, or
the meaning of success.

## Preserve PM-Owned Fields

Do not change any of these as an execution worker:

- goal, scope, exclusions, acceptance criteria, priority, effort, or labels;
- project, milestone, iteration, parent, dependency graph, or assignee;
- agent assignment, queue class/rank, schedule, constraints, reviewer, or
  deferral state.

Use only worker lifecycle operations, bounded task/run events, evidence and
artifact attachment, and the allowed worker status transitions. Do not
transition `resolved -> closed`.

If execution proves the plan invalid, stop or continue only the unquestionably
safe in-scope portion. Record a blocker or discovery; let the PM re-plan.

## Handle Discoveries Without Scope Creep

For a real out-of-scope issue:

1. Check the current task and any Triage items already returned in authorized
   context for an obvious duplicate. If the connected MCP surface permits the
   normal `workspace_list_triage_items` read, a narrow title/source search is
   allowed; absence of a broad search surface does not authorize a browser
   session or speculative endpoint.
2. Create a Triage item only when worker policy permits it and the actor has
   `triage:write`. Prefer `POST /api/agent/discoveries` or
   `agent_report_discovery`, which validates the accepted assignment, current
   task version, running run, and live claim/fence in one attributable action.
3. Include a concise problem statement, evidence, impact, proposed urgency,
   current task ID, assignment ID, and run/trace correlation in structured
   metadata. Include no secrets or raw large logs. When you file through
   `workspace_create_triage_item` or `POST /api/agent/planning/triage` instead,
   always send `project_hint_id`, at least one `labels` entry from the existing
   vocabulary (`workspace_list_labels` or `GET /api/labels`), `priority_hint` (1 to
   10) and `source` (the run that produced it), plus `assignee_hint` and
   `iteration_hint_id` when known. A refusal lists the valid projects and labels.
4. Use a deterministic idempotency key for the logical discovery and preserve
   the returned Triage ID; link the discovery to the current task/source when
   the server supports it.
5. Emit a small discovery event containing the Triage ID.
6. Continue only if the discovery is non-blocking and the current acceptance
   criteria remain valid; otherwise report a blocker and stop safely.

Do not convert the discovery to a task, assign it, reorder it, or absorb it into
the current work. Those are PM decisions.

## Before You Build

Tests pass for the cases that you thought of. Before you edit, list the cases that
the change has to decide, each with its expected result:

| When the change | List |
| --- | --- |
| Depends on a state, role, time or history | Every value the code can hold, empty and missing included; every writer, such as other clients, imports, restores and jobs; the orders in which they can act, also between two reads behind one decision, and changes that are undone again; records older than a new field |
| Follows a rule with conditions or exceptions | Their combinations. Better, turn exceptions round: refused or unknown unless a named fact proves otherwise |
| Shows a value that can be missing | What it says then: "none" and zero do not mean "not known" |
| Changes existing behavior | The same calls at the base and at your head, failing ones too, and the criterion that asks for each difference; two actions in quick succession beside the same two given slowly, which must end alike |
| Takes entered input | The most extreme value accepted, not only an invalid one, such as a date centuries away. Ask whether a value lies in an entered range; do not walk through it |
| Reads more as data grows | Queries or requests for few and for many records, at base and head |
| Writes, or can stop halfway | What stays saved, and what the caller learns, when it is refused, interrupted or repeated |
| Adds or changes a sentence in documentation, help, a message or your report | What makes it true, tried on both sides of each limit it names |

Take each expected result as for a [matrix row](#write-the-matrix), also in a
script that checks your rule, or the script repeats your mistake. Keep the list in
your evidence as `cases`, with each row that does not apply under `not_applicable`,
and ask the PM about a decision that the brief does not make. When the assignment
asks for a check of the list first, record it in an `agent.checkpoint` event, or
send it to your coordinator, and wait before you edit.

**Example.** Only an order that never left the warehouse is refunded without
approval. A version that refuses orders marked shipped passes its tests, but misses
an order shipped in part, returned and reopened, or imported without a mark. The
rule turned round refunds only when the records show that nothing left.

## Check Interface Changes

- Run the frontend suite with the project's documented test command. Rerun a
  failing file alone before you report a failure, and report both runs.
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
  with a `data-surface` name and an "is hidden" heading. Report it as locked, not
  as missing.
- Record the states you looked at in the task evidence.
- When your runtime cannot save or attach a screenshot, report the rendered
  check in writing, per criterion: the steps you took (address, actions, data
  used), the page text or accessibility tree of the part the criterion is
  about, the computed style values it depends on (for example a width, color
  or font size read from the page), and the result you observed for each width
  and each language you checked. A reviewer can repeat these steps; that
  record is the evidence. Never claim a screenshot you could not save.

## Check What The Change Reaches

A change to shared behavior can break code and tests far from the files you
edited. A refusal with a new code or message is the usual case.

1. **List what changed.** Write down the old and new value of each message,
   code, status, log line, field, setting and shared-list entry, and each helper
   whose result, error or side effect changed. Take the old values from the base
   commit.
2. **Search the whole repository, the test tree included,** for the old values
   and for the names that hold them. Search a distinctive part of a message as
   well as all of it, because messages are often built from parts. Follow the
   callers of a changed helper until its result is no longer passed on.
3. **Look for expectations that do not repeat the value:** a test that counts,
   lists or orders every entry of a shared list, a saved snapshot, a generated
   contract, a check that something is absent, a translation, a log filter, or a
   client that maps the code.
4. **Decide for each consumer.** Update it when it is in scope, say why it can
   stay, or report it as a discovery.
5. **Run the tests of every consumer** and the project-wide checks that apply,
   such as the type check, the lint and the contract checks. For a central
   module, one that many parts of the project use, run the wider suite that the
   project's own rules require, not your own selection. When the project has no
   such rule, run the whole suite. A completed, successful CI run that ran the
   required suite for your exact head counts. Without either, it is a gap.

Record the values you searched for and each consumer with its decision. "No
consumer found" is a result only together with the values you searched for.

**Worked example.** Accepting an expired invitation was refused with the code
`invalid` and is now refused with `expired`. The edit is in the invitation
module, and its own tests pass. The search for `invalid` and for the name of the
refusal finds four consumers outside that module: a command-line client that
maps the code to its exit status, a contract test that compares the list of all
refusal codes, a translation table with one entry per code, and a log filter
that counts the old code. The first three are updated in the same change and
their tests run. The log filter belongs to another team, so it is reported as a
discovery. The refusal list is a central module, so the project's wider suite
runs too.

## Run Tests As CI Does

A test can pass in your working copy only because of a file you never committed,
Git data, your own settings or a test that ran before it. Before you submit, run
the new and changed tests, and every other test you use as evidence, like this:

1. **From a clean export of the commit.** Commit, then export the head into a
   new empty folder outside the repository, for example
   `git archive <head> | tar -x -C <empty-folder>`. The export has no untracked,
   ignored or uncommitted file and no Git data. Install the dependencies there in
   the documented way, and check that the tests load the export's code and not an
   installed link to your working copy.
2. **In the CI environment, when the project has one you can run,** such as a
   container image or a documented command. Otherwise a completed CI run for that
   exact head is the evidence, and until it exists the check is a gap.
3. **Away from the user's settings.** Each test creates its own temporary home
   and configuration folders. It never reads or writes the user's, and it does
   not depend on variables you set by hand. To check this, point the home and
   configuration variables of the run at a temporary folder that holds a
   recognizable saved configuration, and remove the user's own settings
   variables. The tests must pass without using that configuration and must leave
   the folder unchanged.
4. **Without changing the source tree.** List the files with their checksums
   before and after the run and compare the lists. A file that a test added,
   changed or deleted is a defect in the test. Turn off the runner's own caches,
   or name them.
5. **In more than one order.** Run each new test file alone and together with
   its suite, and in another order when the runner supports it. A result that
   depends on the order is a defect.
6. **On a migrated database, when the change has a migration or the tests read a
   migrated schema.** Migrate a database that holds rows from the previous
   revision, then run the tests on it. A database created from the current schema
   does not show a failure that appears only after the migration.

A test that needs Git data creates its own repository in a temporary folder.
When a test fails in the export, commit the missing file or correct the test.
Never repair the export.

## Prove That A New Test Can Fail

A passing test shows nothing until it has failed for the right reason. Do this
for each new or changed test that a criterion relies on. When a behavior change
has no new test, do it with the existing test that covers the behavior, or name
the gap.

1. Make a temporary copy of the head. Remove or reverse the behavior there and
   leave the test as it is. Never do this in the worktree you submit from.
2. Run the same command. The test must fail at the assertion that describes the
   missing behavior. An import error, a failed setup, a timeout or the failure of
   another test proves nothing.
3. When the test still passes, it does not detect the behavior. Correct the test,
   commit it and start again.
4. Record the edit, the command and the failing assertion, and delete the copy.

**Example.** The rule is that an expired invitation is refused and creates no
member. In a temporary copy the expiry check is removed. A test that expects the
code `expired` and an unchanged member list fails with "expected expired, got
accepted", so it detects the missing rule. A test that checks only that the reply
has a code still passes, so it proves nothing about expiry and needs a stronger
assertion.

### When A Check Does Not Apply

| Check | Does not apply when |
| --- | --- |
| Search for consumers | Nothing that other code, tests, clients or people rely on changed. |
| Clean export, isolation and order | The change adds or changes no test and uses none as evidence. |
| Proof that a test can fail | The change alters no behavior and adds or changes no test, such as a change to text only. |

Text that a program or a test reads, such as a message, a translation, a
template or a setting, is behavior and not text only. Give each check that does
not apply, with its reason, under `not_applicable`. A check that applies and did
not run is a gap instead.

## Prepare Final Evidence

Before success, map every acceptance criterion to:

- the resulting artifact or observable behavior;
- the exact verification command/check, the revision it ran on and its result,
  with counts for a test run, as in [Record Each Check](#record-each-check);
- any remaining limitation or risk;
- durable commit, pull request, report, or log link where relevant, and a
  screenshot when your runtime can save one.

Keep evidence concise and reproducible. Store large outputs in the designated
artifact system and link them. Re-fetch context after verification; do not
submit against a stale task, assignment, claim, or run.

For canonical success, include `criterion_progress` in the typed submit body:
one entry per current criterion with `criterion_id`, `criterion_revision`,
`state: completed`, and non-empty `evidence`. Include durable artifact URLs in
`artifact_links`. Send the current `expected_task_version` and the exact
assignment/run/claim-generation tuple. Submit records implementation evidence;
independent review records acceptance. A stale criterion revision or changed
scope requires recovery and a fresh assignment, not relabeling old evidence.

### Record Each Check

WorkChord stores the submit `evidence` as you send it, shows it to the reviewer
in the task timeline, and checks its size but not its content. It does not
notice a missing count or a run that tested nothing. Use these fields. A reader
with only the repository and this evidence must be able to repeat your work. The
keys of `delivery_trace`, also for work without a pull request or without any
commit, are defined in [Record Where The Code
Went](claim-run-and-task-state.md#record-where-the-code-went).

```json
{
  "delivery_trace": {
    "repository": "<URL>", "base": "<full SHA>", "head": "<full SHA>",
    "branch": "<name>", "commits": ["<full SHA>"], "pull_request": "<URL or null>"
  },
  "checks": [
    {"id": "expiry", "kind": "test", "revision": "<full SHA tested>",
     "environment": "clean export; <runtime and version>; <database and version, new or migrated>",
     "command": "<folder to start in, variable names and the full command>",
     "passed": 12, "failed": 0, "skipped": 0, "result": "passed"},
    {"id": "expiry-by-name", "kind": "test", "revision": "<full SHA tested>",
     "environment": "clean export; <runtime and version>",
     "command": "<full command with a name filter>",
     "passed": 0, "failed": 0, "skipped": 0, "result": "gap"},
    {"id": "lint", "kind": "other", "revision": "<full SHA checked>",
     "environment": "<tool and version>", "command": "<full command>",
     "observed": "214 files checked, no problem", "result": "passed"}
  ],
  "consumers": {"searched": ["invalid"], "found": ["<path>: updated", "<path>: reported as a discovery"]},
  "negative_controls": [
    {"test": "<path and test name>", "edit": "removed the expiry check",
     "command": "<full command>", "failing_assertion": "expected expired, got accepted"}
  ],
  "gaps": ["expiry-by-name: the filter matched no test", "Migrated database not tested: no database server available"],
  "not_applicable": [{"check": "<name>", "reason": "<why>"}],
  "risks": ["<what stays uncertain although the checks passed>"]
}
```

- **Count every test run** (`kind` `test`). Copy passed, failed and skipped from
  the runner's own summary, and count an error as failed. A test run without
  counts, or in which no test passed or failed, is a gap, even when the command
  succeeded.
- **Say what every other check observed** (`kind` `other`): a lint, a type check,
  a build, a link check, or a look at a page or a record. It runs no tests, so
  leave the counts out; that is not a gap. Give in `observed` what it covered and
  reported. A check that covered nothing, such as a lint over no files, is a gap.
- **Give every check a `result`:** `passed`, `failed` or `gap`.
- **Name what did not run.** Put a missing service, database, tool or permission,
  and every skipped test that a criterion relies on, under `gaps` with what stays
  unproven. Never leave it out and never call it passed.
- **Name what deserves a second look.** Put under `risks` every doubt you have,
  every change that the brief does not name, and every sensitive behavior you
  touched, such as access rights, deleting or migrating data, retries or a public
  interface. The PM turns them into questions for the reviewer.
- **Tie each result to its revision.** Repeat the check at the final head. When a
  result belongs to an earlier commit, say so. For "already true, verified", the
  revision is the base. For work outside a repository, it is the version of the
  deliverable.
- **Keep it portable.** Another person on another client and another machine must
  be able to use it, without a folder you both can open. Never rely on a chat
  transcript, a private folder, a local log or a provider's session token. Link
  only what the reader can open, and otherwise quote the deciding output lines.
  Before you quote a command, a log or a receipt, remove credentials, personal
  data and private addresses, and say what you removed. When the commits are not
  pushed yet, say who shares them.

Name the matching check `id` in each criterion's `evidence` text. Under a
supervising coordinator, put the same fields in your report.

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
