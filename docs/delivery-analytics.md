# Delivery and review analytics

Analytics uses recorded workflow instants and authorized project or iteration
scope. The window includes acceptance, rejection, cancellation and reopen
events within its UTC bounds. Earlier observations may supply the beginning of
an accepted delivery's duration. Reports load window observations plus bounded
prior episode state for relevant and unfinished tasks, rather than all lifetime
events. Coverage identifies those pre-window seeds separately. Older captures
still establish coverage for current tasks even when their completed episodes
fall outside the window.

| Measure | Definition |
| --- | --- |
| Accepted deliverables | Distinct task identities accepted during the window; repeated acceptance events are counted separately |
| Lead time | First recorded capture to acceptance |
| Cycle time | Most recent active or reopened episode to acceptance, including waiting and rework |
| Review delay | Most recent resolution to acceptance |
| Incomplete samples | A known beginning with no terminal outcome at the observation cutoff |
| Missing samples | An accepted delivery without the required recorded beginning |

Durations use elapsed seconds, rounded to milliseconds; the view converts them
to elapsed days of 24 hours. Each mean and median has its own sample count.
Incomplete samples are excluded from averages. Estimates, working-day effort,
status dates and imported lifecycle states do not create measured durations.
An empty sample has an unknown duration, while a measured zero remains zero.

Scope is retained at observation time. Grouping, moves and task deletion do not
rewrite earlier accepted delivery facts. Structural parents do not count as
delivered work. Cancellation ends the observed open episode; reopening starts
another active episode. Restoration clears the current execution boundary and
does not invent a new original capture time. An outcome outside the selected
scope may leave its earlier scoped history incomplete.

Older records without observations remain explicitly uncovered. Closed work
with unknown acceptance is separate from accepted delivery. The view reports
coverage and provides bounded queues for review and execution ownership that
needs attention; opening a task rechecks its current actions and permissions.

The additive observation migration creates no guessed historical events.
Preserve the observation table with the rest of the database's immutable
history when backing up or restoring. See [identity and recovery](identity-and-recovery.md)
for version controls and recovery boundaries.

## Elapsed delivery time

These reads say how long a delivery took from its first commit to its
acceptance, and from there to a verified deployment, and where that time went:

- `GET /api/tasks/{task_id}/delivery-time` for one task,
- `GET /api/iterations/{iteration_id}/delivery-time` for the tasks that are in an
  iteration now,
- the MCP tool `agent_get_delivery_time` with one of the two ids.

They need the same access as the task. Tasks you cannot read are in no count.
The reads use stored facts, never call GitHub, and change nothing. They measure
elapsed time only: they do not state effort, cost or model use, and no schedule,
estimate or status follows from them.

### What the numbers mean

All durations are whole seconds, and all times are UTC.

| Value | Meaning |
| --- | --- |
| `elapsed_seconds` | Time in which at least one job of the stage ran. Overlapping jobs count once |
| `job_seconds` | The sum of all jobs of the stage, however much they overlap |
| `queue_elapsed_seconds`, `queue_seconds` | The same two for the time jobs waited for a runner |
| `working_seconds` | The part of a span in which any stage ran |
| `waiting_only_seconds` | The part in which something is recorded as waiting and no stage ran |
| `unexplained_seconds` | The rest. Nothing is recorded about it, so it is not called a wait |

Working, waiting only and unexplained always add up to the span. Two 30-minute
jobs at the same time are 30 elapsed minutes and 60 job minutes. A review that
overlaps them keeps its own duration.

Failed and timed-out attempts, and work on an earlier revision, stay in the
totals and are also counted apart. The largest waits are ranked by
`alone_seconds`, the part of the wait in which no stage ran.

A value that is not known is `null`, never 0. A job without an end is listed as
`unfinished` and adds nothing: the current time never stands in for an end.

A GitHub job that ended before a runner took it never ran. It does not count as a job
and adds no running time. The time from its creation to its end is a wait for a runner:
it is in the queue numbers of its stage and in the waits, with the reason `queue`. When
no other job of the stage ran, the stage reads `not_recorded`. Skipped jobs count
nowhere. Jobs that a rerun only lists again count once.

What these numbers cannot tell apart:

- A job that waited for an approval, or for another run of its concurrency group, and
  ended without a runner also reads as a wait for a runner.
- A job that got a runner and ended before its first step counts as running.
- Checks of which only some jobs ran count as recorded, so a history can be complete
  although other jobs were cancelled in the queue.

### Where the facts come from

| Stage | Source |
| --- | --- |
| Preparation | Runs, from begin to submission. The end of a run that recovery released does not say when work stopped, so it is listed as `released` and not counted |
| Review | From the later of review assignment and submission to the verdict, waiting for the reviewer included. A person's review records its decision only and has no start |
| Merge, acceptance, deployment | The recorded merge, acceptance and release deployments |
| First commit, CI, main checks | Read by GitHub catch-up. CI are the checks of the pull request; main checks (`main_checks`) are the checks of its merge commit on the target branch, whatever that branch is called |
| Local qualification, waits outside WorkChord, checks outside GitHub | Reported, see below |

A deployment ends the second span when it was accepted, belongs to a release of the
same project that holds the task, went to the environment the release names, and
contains the merge commit. It contains the commit when it deployed exactly that
revision or when GitHub's comparison says so. A later date alone proves nothing, and
a deployment of the pull request's branch proves nothing either, before or after the
merge.

Work without any pull request has no merge commit. Its span ends with an accepted
deployment of exactly the submitted commit, and CI, merge and main checks stay
missing. The task page can show another state than this read: it follows the
newest deployment of each environment, so a rollback or a failed redeployment shows
there, while this span keeps ending at the first accepted deployment. See
[review and delivery evidence](task-domain.md#review-and-delivery-evidence).

### What catch-up reads

**Run catch-up** on a task (`agent_run_github_catch_up`) also reads the workflow
runs and jobs of the pull request and of its merge commit, the author time of the
first commit, and whether a recorded deployment contains the merge. From the list of
runs on the merge commit it keeps one verdict for the task page, and after all other
reads it compares, for each environment that a release with the task deployed to,
the newest deployed revision that is not compared yet. A revision that GitHub does
not know is noted, so that the next catch-up compares the one before it. This happens
only on a server with a GitHub token, which must be allowed to read Actions.

- One catch-up sends at most 20 of these further requests and starts none later
  than 30 seconds after it began. A usual merged pull request needs about seven.
- What stays unread is named in `missing`, for example `truncated` with the number
  of runs, or `rate_limited`. The next catch-up goes on from there. A failed further
  read never fails the catch-up itself.
- An answer that cannot be used, for example because a time is not a time, is named
  `invalid_answer` for the runs, the first commit or the deployment it is about.
  The same holds for an answer that is not JSON at all. Nothing of it is stored, the
  other reads go on, and the next catch-up asks again.
  `failed` means an unexpected error in WorkChord; the server log names its kind.
- What GitHub answers with 404 or 422 is left out alone, and the other reads go on. Any
  other refusal, a timeout, a server error, a failed connection or the request limit
  ends the further reads of that catch-up.
- A run is asked last at the next catch-up when GitHub did not have it, when its answer
  could not be used, or when reading its jobs met a server error or a timeout. So it
  does not keep the other runs from being read. Known limit: a run whose jobs cannot be
  read because of a failed connection or another refusal, at every catch-up, is not
  moved back and can keep older runs from being read.
- Each catch-up lists the runs of every linked pull request again, newest link first.
  With ten or more merged pull requests on one task, the oldest are not reached.
- Main checks and deployments happen after the merge. Run catch-up again once the
  main checks have ended, and once more after the deployment, also for closed tasks.
- Workflow runs with the event `pull_request` count, and `push` runs of the target
  branch on the merge commit. The names of branches, workflows and jobs do not matter:
  the target branch is the one the pull request names. A run started by hand counts
  when the same workflow also ran by itself there. Runs with other events, and checks
  that run only on a push to a feature branch, are not read.
- If several tasks share a pull request, a commit belongs to the task whose key it
  names in a line of its own, for example `WorkChord-Task: WC-123`. Without such lines
  the first commit of a shared pull request stays unknown.

### Reporting a stage

`POST /api/tasks/{task_id}/delivery-stages`, or the MCP tool
`agent_record_delivery_stages`, takes up to 100 entries. The names in this example are placeholders:

```json
{"entries": [
  {"stage": "local_qualification", "source": "local-ci", "instance": "build-host", "external_id": "job-17",
   "revision": "<full commit>", "started_at": "2026-12-01T10:00:00+01:00", "finished_at": "2026-12-01T10:30:00+01:00",
   "outcome": "passed"},
  {"stage": "wait", "source": "local-ci", "instance": "build-host", "external_id": "hold-3",
   "reason": "publication_hold", "evidence_url": "https://example.com/holds/3", "started_at": "2026-12-01T09:00:00Z"}
]}
```

- `source`, `instance`, `external_id` and `attempt` name the work. `source` is the
  system that did it, not the client that reports it, so another client that reports
  the same job adds nothing. Repeating a report changes nothing, and start and end
  may come in separate reports in any order.
- Times are texts in ISO 8601 form with a zone. A number is refused, also as a text.
- Wait reasons are `authorization`, `reviewer_availability`, `quota`,
  `failed_dependency` and `publication_hold`. Each needs a link to its evidence.
- An agent reports on tasks it has or had an assignment on. Anyone who can edit the
  project can report too.
- Two reports with different times for one job are a conflict: the job is listed and
  not counted. Someone who can edit the project voids it with
  `{"void": [{"source": "...", "instance": "...", "external_id": "..."}]}`, and the
  corrected job gets a new id. A voided entry stays listed with who reported and who
  voided it.
- A task takes at most 2,000 reported entries. A report that would pass this limit is
  refused whole. Repeated entries and voids do not count.
- Send several entries in one report where you can. A read is refused when its tasks
  hold more than 20,000 stored records together, and each report is one record: ten
  tasks filled with single entries make the read of their iteration fail.
- There is no field for free text, and values that look like a credential or a claim
  are refused.

### Complete and incomplete

`history` is `complete` only when every stage is recorded for the current
submission: first commit, run, local qualification, CI, review, merge, main checks
and deployment, with nothing unfinished or unread. Otherwise `missing` names each
stage and why. Work without a linked pull request reads `no_pull_request_link`; it
never counts as complete. A history also stays incomplete when GitHub deleted a run
that was still going when it was read.

A repository without CI, or whose checks run outside GitHub Actions and are not
reported, still gets both spans, its review and its waits. `ci` and `main_checks` then
read `not_recorded`, and the history stays incomplete.

An iteration gives the number of tasks behind each median, and how many are still
open or cannot be measured. Canceled and superseded tasks are counted apart. A job
that several tasks share through one pull request counts once. Facts recorded on a
parent task are not included.
