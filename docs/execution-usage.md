# Execution usage and advisory budgets

An authorized runtime records usage against an exact run using
`POST /api/agent/runs/{run_id}/usage` or `agent_record_execution_usage`.
Read the current report with the corresponding GET or
`agent_get_execution_usage` before appending a correction.

People who can read a task also see each of its runs' latest report in GET
`/api/agent/runs`; it is the same declaration, with `independently_reconciled: false`.

Declare `reporting_mode: attempt_total`, a deterministic `report_id`, source,
provenance, UTC interval and coverage. Named quantities retain observed zero
and explicit unknown values. Complete coverage requires a reported quantity,
cost or explicit human effort; unavailable coverage contains no measured values. Delta reports are
not accepted by this interface.

Identical report content replays its receipt. Reusing an ID for different
content conflicts. A correction uses a new ID and the current
`expected_previous_digest`; earlier reports remain immutable and the latest
attempt total is counted once. The limit is 32 report revisions per attempt.
Reporting preserves execution state, claim ownership and task acceptance.

Optional reported cost requires its currency. Optional pricing basis captures
the unit, price amount and quantity, currency, source, quote timestamp and
version. Estimates use that saved basis; changing model metadata does not
reprice existing reports. Currencies remain separate, with no implicit
conversion. Quantity precision is six decimal places; money preserves up to
twelve decimal places. Unknown values remain unknown.

Reports are actor declarations, with `independently_reconciled: false`.
Simulation quantities and costs have separate totals and are excluded from
measured spending. Explicit human effort requires manual-report provenance;
elapsed cycle or review time does not supply labor effort.

## Token quantity names

Report token counts under these canonical quantity names so a model card's
list prices can price them: `input_tokens` (uncached input), `output_tokens`,
`cached_input_tokens` (input read from the cache) and `cache_write_tokens`
(input written to the cache). Other names are kept but are not priced.

## Supplier quota

A workspace admin registers supplier accounts under **Team → Quotas** and
assigns an account when connecting the agent or through **Link agent** on the
account. Give each subscription login or API billing account a recognizable
name, even when they use the same provider and harness. Several agents can draw
on the same account. Each agent can have one current assignment. Review older
automatic assignments in Quotas by confirming the account the agent uses or
moving it to the correct one. If the supplier login changes in the harness,
update the assignment in WorkChord.

`POST /api/agent/supplier-quota/measurements` and MCP
`agent_report_supplier_quota` attribute a measurement using the saved
assignment of the authenticated WorkChord agent. An eligible unassigned agent
gets `supplier_account_not_set` and an instruction to ask a workspace operator
to assign an account. Take a new reading after assignment. A reading whose
`observed_at` predates the assignment gets
`supplier_measurement_before_assignment`.

### Read subscription limits from the connected runtime

WorkChord observes quota. Only the provider, the user or a separate authorized
user workflow controls resets. The recorded time is a prompt to read again.
A projected balance after that time does not establish available capacity.

Use one private capture file per instance, actor, subscription login and
model scope. An event must come from the runtime signed into that login.
Stop the feed and check the assignment before changing logins. Keep credentials
and full status events out of files and command arguments.

- **Codex** can read the [local app server](https://learn.chatgpt.com/docs/app-server)
  through `account/rateLimits/read`. Run the check in the linked login's
  environment. A profile with extra limits can supply a portable event instead.
- **Claude Code** can send its existing [status line input](https://code.claude.com/docs/en/statusline)
  to `quota-capture` with `--harness claude-code`. Only the seven-day meter and
  an exhausted five-hour window are used. Missing subscription data stops the check.
  Pass the whole input: `quota-capture` reads `session_id`,
  `cost.total_api_duration_ms` and `context_window.current_usage` to tell a new
  answer from a repeated display.
- **Antigravity** can supply a structured [usage report](https://antigravity.google/docs/cli/commands/usage/)
  from its own flow. Use `--harness antigravity` and map the applicable group
  with `--window gemini-weekly=weekly`, for example. Use a separate binding for
  a group with an independent allocation. Never combine unrelated percentages
  or infer the reset of one group from another. Pass each report as the command
  printed it. A report identical to one that the capture remembers renews
  nothing. That two runs of the command always print different reports has not
  been observed. A newer report that the capture does not remember counts as a
  new reading when its five-hour bucket differs from that of both kept readings,
  also with an unchanged weekly figure; a bucket that still shows a passed reset
  refuses the report. After a session limit such a report can free the agent.
  Whether the command reads the figures again, and what it prints for a
  five-hour window that has ended, has not been observed. Run the command after
  the limit and never pass a stored report with a new time.
- **Other subscriptions** can pipe the existing WorkChord measurement format
  with `--portable` and the registered harness name. Include the original
  `observed_at`, real weekly windows with `key`, `used_percent` and `resets_at`,
  and `session_limited_until` only for an actual session stop. Map each
  additional source key to an existing applicable window with `--window`.
  Every event that is later than the latest reading and at most ten minutes old
  counts as a new reading, also with the same figures: it can free an agent
  after a session limit and confirm a lower figure. Set `observed_at` to when
  the figures were read, and never give old figures a new time, for example at
  the end of a window.

For example, the following commands consume a live Claude Code status event on
standard input and compare the latest reading with WorkChord. A native event
does not tell `quota-capture` when it was produced. Pass that time (for Claude
Code, when it ran the status line command), with the time zone, as
`EVENT_TIME`. Keep that time on redelivery and never use the time of a retry.
The time says when the event was produced. The figures can be older, for
example by the length of a long answer. The reference names resolve to agent
credentials in the instance profile.

```sh
workchord-iteration quota-capture --instance-profile "$INSTANCE" --actor-id "$ACTOR" --account-id "$ACCOUNT" \
  --harness claude-code --observed-at "$EVENT_TIME" --readings "$PRIVATE/claude-status.json"
workchord-iteration quota-check --instance-profile "$INSTANCE" \
  --actor-id "$ACTOR" --account-id "$ACCOUNT" --secret-ref worker --reader-ref pm \
  --readings "$PRIVATE/claude-status.json" --state "$PRIVATE/claude-journal.json"
```

The check makes no remote writes by default. It prints a `comparison` with the
recorded and the observed usage and remainder of each window, also when it
holds. `unsynchronized` means that the provider shows another figure than
WorkChord recorded: the check holds until you record it. `superseded` means
that recording the reading would change nothing, because WorkChord has a later
one or because it could be a session window (see
[Which reading counts](#which-reading-counts)). `unavailable` means that
WorkChord has no reading.
Add `--report` to record a verified observation in WorkChord. Use `--boundary --report` for fresh
start and end readings. The capture keeps two normalized observations.
A changed reset, or less use than recorded, needs two distinct, agreeing readings
no more than ten minutes old.
Repeated display events without fresh meter evidence do not confirm a reset.
Wait for the next genuine event if data is missing or stale. After a
change, check the plan, assignment and reviewer again before dispatch.

After a check with `--report` has found the week used up, further checks hold
until the recheck time that it named, also when the provider already shows less
use. To record such a lower figure earlier, use `--boundary --report`. The same
rules for agreeing readings apply then.

The commands cannot see which login a runtime uses. A reading from another
login than the linked one, also from Codex, counts as one of the linked
account.

To wait until WorkChord records another quota state, watch the actor with
`workchord-iteration wait --quota`. See
[Waiting for a change and reading state](runbooks/iteration-wait-and-read.md#waiting).

#### A new event with the same figures

A native event with the figures of the latest reading can renew the time of
that reading. It never counts as the second, confirming reading. It renews only
when it is newer than the reading and:

- for Claude Code, comes from a session that the capture already knows, has more
  API time than the remembered events of that session, and has token counts of
  the last answer that none of them had. These counts are those of the main
  conversation, so answers of subagents do not change them.
- for Antigravity, is another report than the ones that the capture remembers.

The first event that the capture notes for a Claude Code session, or for an
Antigravity capture file, renews nothing: with the figures of the latest reading
it is refused as `Duplicate supplier observation`. An event with the figures of
the reading before the latest is refused as well.

To know an event again, the capture file remembers up to 16 events and refuses
one that it remembers. For Claude Code it keeps hashes of the session
identifier, of the token counts and of the figures, and the API time. For
Antigravity it keeps hashes of the report and of the figures. It keeps no
session or conversation identifier.

Claude Code leaves a window out of its status line input once the window has
ended, and runs the status line by itself at that moment. This was read in
version 2.1.326 and has not been observed. A newer Claude Code event without a
five-hour window that shows no new answer is judged by its seven-day figure and
reset alone. If they are those of one of the two kept readings, it is refused as
`Duplicate supplier observation`: it does not free an agent after a session
limit and does not confirm a lower figure. An event without the fields named
above never shows a new answer.

The capture can compare an event only with those that it remembers. Pass every
run of the status line command, also while a limit lasts. The display at the end
of a limit can still count as new, and free the agent with a figure from before
the limit, when the event of the last answer was not passed or was refused, when
the capture file is new, or when several idle sessions show different seven-day
figures.

### What a recorded reading allows

WorkChord knows only the readings it was given. Every read that shows capacity
returns an `observation` that says how far the recorded evidence can be
trusted: the capacity and account reads, the catalog and binding reads, a
task's model options, a profile's capacity and the iteration's quota
utilization and findings. It names the window, `source`, `confidence`,
`observed_at`, `age_seconds`, `expires_at`, `resets_at` and the `next_action`.
It holds no amounts.

| State | Meaning | What to do |
| --- | --- | --- |
| `current` | The reading is at most 24 hours old and its window has not reset. The reason `newer_reading_unknown` is a reminder that the provider can already show more use. | Compare the live figure with `quota-check` before dispatch. |
| `not_applicable` | Approved free local work, or a local model. No supplier limit applies. | Nothing. |
| `expired` | The reading is older than 24 hours. | Record a new reading. |
| `reset`, reason `quota_window_reset` | The window reset and nobody has read it since. The full window shown is an assumption. | Record a new reading. |
| `reset`, reason `session_limited` | The agent's own session limit has ended by the clock, and no reading that answers for this agent has followed. The figure and the times are those of the account's saved reading. | Record a new reading of this agent, or enter one as an admin. See [After a session limit](#after-a-session-limit). |
| `unavailable` | No reading was ever recorded, or the agent has no usable supplier account, window, model binding, local approval or cost allocation. `reason` names which. | Record a reading, or correct the source under **Team → Quotas**. |
| `exhausted` | The window, the cost total or the agent's allocation is used up. With `quota_reserved_by_open_work` the estimates of running work take the rest. | For a used-up window, wait until `expires_at`, then record a new reading. For a cost total or an allocation, review the cost limit. With `quota_reserved_by_open_work`, record a new reading: there `expires_at` is only the end of the reading's validity, and waiting for it does not end the hold. |
| `paused` | The agent's own session limit still runs, until `expires_at`. | Wait. An agent with a subscription then needs a new reading of its own or an admin's entry, see [After a session limit](#after-a-session-limit). An API account needs none. |
| `restricted` | You may read this plan, but not supplier quota. | Ask a planning reader. |

Only `current` and `not_applicable` allow a start. When several windows apply
to a model, the worst one decides. An API account is judged by its cost total
and allocation (`confidence: booked`). It needs no provider reading and never
expires.

Reading an observation, a plan or a schedule preview writes nothing and never
contacts the provider. A newer reading that counts changes the next decision,
even when the earlier one was less than a day old.

In the web app the same words describe the reading wherever capacity is shown:
Plan's supplier quota and agent rows, a task's model choice, the routing
candidates of the pipeline and **Team → Quotas**. Each gives the state, the
saved reading's time and age, its confidence, what waits and who acts next. A
link and the command appear only for a person who may record a reading. When a
reading runs out on an open page, the page stops calling it current and asks
the server once more. The ledger marks a reading that did not count. While the
page is visible, Plan's open capacity table reads each agent row that plans by
supplier quota again every two minutes, so a session limit that starts appears
there without **Refresh**.

A row of the plan's quota utilization belongs to an account and a model. It
does not show the session limit of one agent: while the limit runs, the agent's
capacity says `paused`, and after its end it can say `reset`. The plan row can
still say `current` all that time.

### After a session limit

A session limit belongs to one agent. When it ends, the older weekly reading does
not count again for this agent by itself. `workchord-iteration dispatch` and
`coordinate` hold new work for it until one of these is recorded:

- **A new reading of the same agent.** `quota-check --report` sends it, also when the
  weekly figure has not changed. Without `--report` the check sends nothing and
  holds. A runtime that is read through `quota-capture` has to send a new status
  event first, and the check has to run at most ten minutes after it.
  With Claude Code the display at the end of the limit normally does not count
  (see [the rule](#a-new-event-with-the-same-figures)). The first answer after it
  normally brings a new five-hour window, so its event is accepted. If that event
  is refused, or the check comes too late for it, the agent stays on hold until a
  later event [renews the reading](#a-new-event-with-the-same-figures) or shows
  other figures (for Claude Code, a five-hour window that is only left out counts
  as such only with a new answer) and is reported, or until an admin enters the
  usage. A Claude Code host that does not pass the fields named there, or that
  sends only one event for each session, cannot renew a reading.
- **An admin's entry** under **Team → Quotas**, for an agent whose runtime cannot be
  read. It has to be observed at or after the end of the limit, and entered once
  that end has passed. It counts for a window that applies to a model with an
  enabled binding of the agent. One entry can free several agents of the account.

**Which report is a new reading.** WorkChord has to count at least one window of it, for
whichever model: the receipt then says `quota_recorded: true`. A report without a
window, or with windows that are only kept for the record, leaves the hold in place.
A reading that the agent took between the report of the limit and its end counts too,
if it names no limit. A report observed before the agent's last reading changes
nothing here.

**What a report says about the limit:**

- A time that was already over when the agent looked, also by WorkChord's clock, counts
  as no limit. A time that still lay ahead then sets the limit, also when the report has
  no window.
- While a limit still runs, a newer report without a limit ends it at once, also when
  the report has no window.

The hold also ends when a person links the agent to another account, merges its account
into another one, or unlinks the agent and links it again. Then the readings of the
account that it is linked to decide.

A reading that another agent of the account records does not free the agent. Other
agents are not held by its limit. API accounts and approved free local work need no
reading after a session limit. If the week is used up as well, or the weekly reading
is more than a day old, the agent shows `exhausted` or `expired` instead of `reset`,
and what is said there applies.

**What this changes for a team with session limits:** automatic work used to go on
at the end of the limit while the weekly reading was still valid. Now it waits for
a new reading or the entry, so let the agent's host run
`quota-check --report` when the limit has ended and, for a runtime read through
`quota-capture`, that runtime has given a new reading. Claude Code normally gives
one with its first answer after the end, for example to a message that a person
sends. A check before that normally holds. Starting work by hand stays possible:
WorkChord itself refuses no assignment, claim or start because of a session
limit.

### What the quota drift counts

`supplier_quota_drift` is a warning and refuses no schedule commitment. It
compares the open work of this iteration on a supplier account that starts
before the present window resets, also when it started before that window began,
with what the window has left. For an API account the window is the billing
month; an agent's allocation is not part of this finding. A subscription window
that holds only some models counts only their work. A window is compared only
when at least one model of this iteration that it holds has no
`supplier_quota_unknown` finding for the window's account.

A preview judges it on the start dates it proposes, an apply on those it saves,
and a run that fails on the saved ones it keeps. Work moved behind the reset
leaves the drift, and work moved before it can enter. A task is not in it when
it has no start date or no effort estimate, or when its use of the account
cannot be calculated, for example because its model has no rate there. A task
that starts on the day of the reset, taken in UTC, is in it only when the reset
is later than 12:00 UTC. A task counts with its whole effort, also when it ends
after the reset. `tasks_at_risk` names, by start date, the first task in the
drift that does not fit and all that follow it there. Reviewed remaining effort
replaces the first estimate.

### Which reading counts

The newest reading sets the use and the reset of its window. A session window
of about five hours that is sent as `weekly` must not make a used-up week look
free. WorkChord therefore compares the reset of a reading with the recorded one:

| Reset of the reading | Effect |
| --- | --- |
| At most one hour before or after the recorded one | Use and reset count. |
| More than six hours after the observation | Use and reset count, also when they are lower or earlier. A reset later by a day or more opens a new window. |
| Within six hours of the observation and more than one hour from the recorded one, with equal or higher use | The use counts. An earlier reset is ignored; a later one counts. |
| The same, with lower use | Nothing changes. The receipt says `quota_recorded: false` with the reason `possible_session_window`. |

An earlier reset is not ignored when the recorded one was only assumed because
the last one passed unobserved. A reading older than the recorded one changes
nothing either (`newer_reading_recorded`). Both stay in the ledger as
superseded.

After `possible_session_window`, check that the reading is of the weekly
window. If it is, the recorded reset is wrong. Report again after the reset that
the reading named, at most six hours later. An admin does not have to wait and
sends the observed usage with the correct `resets_at` to
`POST /api/supplier-accounts/{account_id}/observations`. Correct a wrong reset
the same way whenever you notice it, because a used-up week is held until the
recorded reset.

These cases cannot be told apart from a genuine weekly reading:

- A session window that ends within an hour of the recorded weekly reset can
  still lower the recorded use, for at most the last six hours of the week.
- A session window sent as the first reading, or as the first one after a
  reset, counts as the week until it ends, at most six hours.
- A window of another length, for example a daily one, sent as `weekly`.
- A reading from another login than the one the agent is linked to. Check the
  login before you report.

### After a lost report

`quota-check --report` writes a report to its journal, the `--state` file, before
it sends it. If the request or its answer is lost, the report stays there as
`pending`. A check without `--report` then changes nothing and holds. A check with
`--report` settles the pending report before it takes a new reading:

| What it finds | What it does | What it says |
| --- | --- | --- |
| WorkChord recorded the report. | Clears it. | `Measurement reconciled` |
| WorkChord kept it for the record, without counting it. | Clears it. | `WorkChord kept the reading only for the record` |
| No entry. No reading as new is recorded, and the windows are the same and still open. | Sends the same report again, with its original time. | One of the first two texts. If the server does not answer or refuses it, except for the last reason below: `I/O failed` or `Measurement refused`. |
| As before, but the agent has reported a later session limit since. | Sends nothing until that limit ends, or until a window of the report ends first. | `Unconfirmed actor measurement. Reconcile the supplier ledger` |
| No entry, and the report is not sent again for one of the reasons below. | Notes the time. A check ten minutes later or more looks again and sets the report aside if there is still no entry. | First the reasons and the time from which a check sets it aside, then that it is set aside. |
| WorkChord recorded the report, but does not show its session limit. | Holds until that limit ends, then clears the report. | `Unconfirmed session hold` |
| The ledger or the capacity cannot be read. | Changes nothing. | `WorkChord read failed` |

All of these hold. Once the report is cleared or set aside, run the check again. It
takes a new reading by the usual rules. A capture file needs a new status event
for that.

A refusal ends when the operator corrects the access, the account or the server.
Otherwise each check tries again until a window of the report ends. That takes at
most seven days and one minute.

A report is not sent again for these reasons:

- `newer_reading_recorded`: a reading that is as new or newer is recorded, for
  example one of another agent on the same subscription.
- `window_ended`: a window of the report has ended, or the one recorded in
  WorkChord.
- `windows_changed`: other windows apply to the agent's model now.
- `supplier_measurement_before_assignment`: the agent was linked to the account
  again after the reading.

The journal keeps each report that was set aside under `set_aside`: the `report`
itself, the `reasons`, `missing_since` for the first look without an entry and
`set_aside_at` for the last one. It says only that WorkChord had written no entry
of the report by `set_aside_at`. If the server finishes the request later, the
report still gets its one entry in the ledger, unless the server refuses it. It then
counts for each window without a newer reading, until a newer one is recorded.
A database that was restored from a backup can hide an entry, and a server clock
that was set back by more than five minutes can hide one behind the first 100
entries. The ten minutes are those of the host's clock.

These holds need a person:

- **The agent belongs to another account now.** The check says `Supplier binding
  unavailable`, or `A linked subscription with a known harness is required` when
  the old account is disabled, for example after a merge. An admin can turn the
  account on again and link the agent back. If the change is permanent, check the
  new account with a new `--state` file, and with a new capture file if you use one.
  The old journal does not work for another account (`Different quota journal
  owner`). Keep it, because it still holds the report.
- **The journal cannot be read, or belongs to another agent, account, harness or
  instance.** The check changes nothing in it. Check the path first.
- **The built-in Codex reading and a second window.** The check says `Check
  coverage of supplier limits` whenever another window applies to the model, with
  or without a pending report. An admin changes the models of that window, or the
  host supplies a portable event with `--readings`.

### When dispatch waits for a reading

`workchord-iteration dispatch` and `coordinate` start work only on a `current`
or `not_applicable` observation. The dispatcher's lane shows the hold as its
`reason`, with `next_owner`, `corrective_action` and the `quota_observation`:

| Hold | Who acts | Next step |
| --- | --- | --- |
| `supplier_reading_required` | worker | Record a reading of this agent with `quota-check --report`. If the runtime cannot be read, an admin enters the observed usage under **Team → Quotas**. The same helps when `quota-capture` keeps refusing the events as `Duplicate supplier observation`, see [After a session limit](#after-a-session-limit). |
| `supplier_session_limited` | worker | Wait until the session limit ends. For an agent with a subscription, then record a reading of this agent. |
| `supplier_quota_exhausted` | PM | Wait until the observation's `expires_at`, or plan the work on another supplier. If the live weekly figure is lower, record it: that ends the hold, unless the supplier reset the week early. |
| `supplier_cost_limit_reached`, `agent_cost_allocation_reached`, `agent_cost_allocation_missing` | PM | Ask an admin to review the total or the allocation. |
| `supplier_source_unavailable` | operator | Link the agent to its supplier account, or approve free local work, in Quotas. |
| `supplier_observation_unavailable` | operator | Update the server, and check that the dispatch reader may read supplier capacity. |

The coordinator reports the same causes as `refresh_capacity`,
`wait_session_limit`, `wait_quota_hold`, `check_capacity_units`, `check_capacity_availability`,
`check_capacity_account` and `check_capacity_source`, for the PM, the worker
and the reviewer. The hold ends by itself on the first poll after the cause is
gone. Work that is already running, and approved free local work, goes on. The
server itself does not refuse an assignment, a claim or a start because a
reading is old or missing. It refuses used-up quota and reached cost limits.

### API billing accounts

Each accepted usage report for an API run updates the month window of the
account that reserved the run. Moving an agent changes which account covers
new runs. Earlier charges and their corrections stay on the original account.
The report is converted to the account's currency in this order: the reported
cost in that currency (exact); the canonical token quantities times the list
prices of the single active model card linked to the run's catalog model (an
estimate; cache writes without their own price cost 1.25 times the input
price, price cliffs are not applied, and the prices are kept with the booking);
the report's own pricing basis (an estimate). Costs in another currency are
never converted. A correction books only the difference to the previous
revision, and both bookings stay visible in the account's ledger. Resending a
report, or reading and reconciling the run, books nothing more.

A run's expected charge is the model's weight times the task's remaining effort
(at most 8 hours) when the model has a weight, else the account's default run
charge. It is reserved from the run's start until its report is booked; the
booking releases the reservation. A report with unavailable
coverage or that cannot be converted, or no report within 30 minutes of the
run's end, books the expected charge as provisional and flags the run
(`unreported` or `unconvertible`); a later usable report books the difference
and clears the flag. Partial coverage books the larger of the converted amount
and the expected charge and flags the run `partial`. Simulated reports are
never charged.

For a subscription, WorkChord reserves the run's estimate against the weekly
window. The next measurement after the run ends replaces that reservation.
The whole account reading remains authoritative, even if several people or
agents were using the subscription. A run with no measurement within
30 minutes of its end is flagged `unmeasured`.

### Reviewing subscription activity

The agent sends its normal readings before and after the run. A trusted
supervisor with workspace admin access can then report how the account was
used between those readings. Keep admin credentials outside agent sessions.
Use `GET /api/supplier-accounts/{account_id}/runs` to find the settled run
and the two ledger entry IDs. The charge can have `basis=measured` and
`estimate=true` together. The account was measured but the worker's share
is still an estimate.

Send the complete activity record once to
`PUT /api/supplier-accounts/{account_id}/runs/{run_id}/attribution`.
Use the following shape for a half-hour interval with five minutes of waiting.

```json
{
  "before_entry_id": 41,
  "after_entry_id": 43,
  "actor_id": 7,
  "observed_model": "worker-model",
  "coverage": "complete",
  "worker_sessions": 1,
  "planner_sessions": 0,
  "reviewer_sessions": 0,
  "other_sessions": 0,
  "active_seconds": 1500,
  "waiting_seconds": 300,
  "resolution_percent": 1
}
```

Derive the counts and active time from the supervisor's record across the
subscription. Use the actual observed model alias and the smallest increment
shown by the meter, in percentage points. A whole-percent display has a step
of 1. Count all non-worker sessions, even when they have no run charge.
Exclude idle time from active seconds. If coverage is incomplete, report
`partial` or `unknown` and leave unobserved time unassigned. Omit prompts,
credentials and session identifiers. Exact retries return the saved receipt.
A conflicting report or a different observation pair is refused.

A completed run needs matching model and session evidence, exclusive use,
at least six active minutes and a fully accounted interval within one
weekly window. A canceled or mixed run, a reset or conflicting activity
prevents attribution. The receipt gives the reason. The operator report
records a zero-amount audit entry and cannot debit the account a second time.
Previously recorded samples remain in the history. Those without reviewed
activity cannot determine a new planning rate.

## Model capacity

A model's consumption weight is the number of quota units per active hour.
For API accounts WorkChord uses the median cost per run hour from up to
ten settled reports once three are available.

For subscriptions, WorkChord divides the total change in the last ten
eligible intervals by their combined active hours. A flat meter contributes
time and uncertainty. It provides no evidence of exact zero use. Each pair
adds one display step to the possible error in the total change. The lower
bound stops at zero. These bounds describe display resolution only.

A suggestion requires at least three reviewed intervals and one active hour.
The total resolution error must be at most 25% of observed consumption.
Dropping any single interval must change the rate by at most 25%. The
`weight.subscription_learning` fields show active hours, flat readings,
the rate bounds and whether the evidence is insufficient, coarse, variable
or sufficient. Rates and their bounds are hidden from restricted readers.

When evidence is insufficient, capacity shows `learning`. The next run uses
the account default estimate. A plan that lost its measured rate reports
unknown quota. Actual exhaustion still blocks dispatch. An operator can
supply `person_weight` through
`PUT /api/supplier-accounts/{id}/models/{catalog_key}`. It takes precedence
over any suggestion until cleared with `null`.

`GET /api/supplier-capacity` (filters `account_id`, `catalog_key`, `actor_id`)
returns, per model and per agent, the windows that apply to the model, the
smallest remainder among them, the weight with its source and sample count, and
the available units and hours (units divided by the weight). Subscription
agents share their account's remainder; an agent never sees more than its
account has left. An API agent's available units are the lesser of its
account's remainder and its allocation's remainder (`allocation_remaining`);
an API agent without an allocation has none available
(`agent_cost_allocation_missing`). Without an account or a measurement the capacity is
`unknown`; without a weight it is `learning`; neither reads as zero. Catalog
and binding reads include the same `capacity`. Planning readers see hours, not
money or weights.

`GET /api/supplier-accounts/{id}/runs` lists each run's charge: its estimate,
the measurements around it, the booked total, the basis and the flag. The
account read counts the flagged runs of the last 7 days.

## Supplier limits

An API account's month limit is the cost total a person sets. Each API agent
gets an allocation out of that total (`PUT /api/supplier-accounts/{id}/allocations/{actor_id}`),
and the allocations never sum above the total (`cost_allocation_exceeds_total`
names the total, what is already allocated and the amount requested). Only a
person with workspace admin access sets or raises the total and the allocations,
never an agent key; raising either needs a reason, and every change is a ledger
entry naming the person, the old and new amounts and the reason.

Workspace admin access is the same as for every other admin change: a signed-in
owner or operator, a trusted-local browser after its local admin code, or the
admin key. Any other session, an unconfirmed trusted-local browser included, is
refused the admin changes to supplier accounts (creating, renaming, merging,
observed quota and corrections, linking agents, model weights, totals, quota
windows and allocations) with `operator_required`. Changing a quota window or
its total (`PATCH /api/supplier-accounts/{id}/windows/{key}`) and setting or
removing an allocation are also sensitive admin changes: a browser session needs
a confirmation from the last 15 minutes, and without one is refused with
`step_up_required`, which in a trusted-local workspace asks for a local admin
code (see [confirming sensitive admin changes](identity-and-recovery.md#confirm-sensitive-admin-changes)).
The admin key is not asked.

Work is handed to an API agent only while its allocation and the account total
both have at least the account's minimum reservation left (`min_reservation`,
by default 1% of the total). Assignment creation and task claims check this
without reserving anything. A run start checks it again under the account lock
and reserves the smaller of the expected charge, what is left of the
allocation and what is left of the total, so parallel starts of several agents
cannot together reserve more than the total. A run whose actual cost exceeds
its reservation is still booked in full; that overrun is the only way spending
passes a limit. A refused start names the limit (`agent_cost_allocation_missing`,
`agent_cost_allocation_reached` or `supplier_cost_limit_reached`) with the
total, spent, reserved and remaining amounts, the agent's allocation, spent and
reserved amounts, and the amount the run would have reserved. The agent's
queue shows the same code as a blocker.

A subscription account whose weekly window is measured at 100% holds new work
for its agents (`supplier_quota_exhausted` with the window's reset time) until
the measured reset; a sub-limit window holds only the agents whose model it
applies to. A later measurement below the limit in the same week lifts the hold.
When the supplier resets the week early, the hold of the old week stays until
the old reset, because a reading of another login looks the same. Until then the
observation says `exhausted` with the end of the hold as `expires_at`, whatever
the new window shows, and no entry in Quotas ends it earlier.

Reaching a limit (a weekly window used up, the total, or an agent's allocation)
is noticed once per window instance and limit: the account read lists the
notice with the amounts, the PM agents and admins it is for, and an
`agent.supplier_limit_reached` event is sent. The account read also shows each
allocation's spent and remaining amounts and whether its limit is reached;
planning readers see percentages only.

## Totals

Analytics and `GET /api/tasks/execution-usage` expose authorized scoped totals,
missing/partial reports, accepted-outcome linkage, review/rework/recovery
observations and optional advisory budgets. Scope remains the first report's
scope through corrections. The window includes attempts started or reports
received within its bounds. Budget comparisons use covered reports in the
selected currency and do not change execution policy. Independently reconcile
provider receipts before treating declarations as verified spending.

See [delivery analytics](delivery-analytics.md) for outcome and duration
definitions, and [identity and recovery](identity-and-recovery.md) for access
and version controls.
