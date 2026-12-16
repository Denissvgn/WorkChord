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
- **Antigravity** can supply a structured [usage report](https://antigravity.google/docs/cli/commands/usage/)
  from its own flow. Use `--harness antigravity` and map the applicable group
  with `--window gemini-weekly=weekly`, for example. Use a separate binding for
  a group with an independent allocation. Never combine unrelated percentages
  or infer the reset of one group from another.
- **Other subscriptions** can pipe the existing WorkChord measurement format
  with `--portable` and the registered harness name. Include the original
  `observed_at`, real weekly windows with `key`, `used_percent` and `resets_at`,
  and `session_limited_until` only for an actual session stop. Map each
  additional source key to an existing applicable window with `--window`.

For example, the following commands consume a live Claude Code status event on
standard input and compare the latest reading with WorkChord. For native
events the trusted runtime supplies the original timestamp, including the
time zone, as `EVENT_TIME`. Keep that timestamp on redelivery. Never use the
time of a retry. The reference
names resolve to agent credentials in the instance profile.

```sh
workchord-iteration quota-capture --instance-profile "$INSTANCE" --actor-id "$ACTOR" --account-id "$ACCOUNT" \
  --harness claude-code --observed-at "$EVENT_TIME" --readings "$PRIVATE/claude-status.json"
workchord-iteration quota-check --instance-profile "$INSTANCE" \
  --actor-id "$ACTOR" --account-id "$ACCOUNT" --secret-ref worker --reader-ref pm \
  --readings "$PRIVATE/claude-status.json" --state "$PRIVATE/claude-journal.json"
```

The check makes no remote writes by default. Add `--report` to record a
verified observation in WorkChord. Use `--boundary --report` for fresh
start and end readings. The capture keeps two normalized observations.
A changed reset needs two distinct, agreeing readings no more than ten minutes old.
Repeated display events without fresh meter evidence do not confirm a reset.
Wait for the next genuine event if data is missing or stale. After a
change, check the plan, assignment and reviewer again before dispatch.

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
