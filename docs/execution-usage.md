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

When the reporting agent is linked to an API supplier account, each accepted
report changes that account's month window once, in the same transaction.
The report is converted to the account's currency in this order: the reported
cost in that currency (exact); the canonical token quantities times the list
prices of the single active model card linked to the run's catalog model (an
estimate; cache writes without their own price cost 1.25 times the input
price, price cliffs are not applied, and the prices are kept with the booking);
the report's own pricing basis (an estimate). Costs in another currency are
never converted. A correction books only the difference to the previous
revision, and both bookings stay visible in the account's ledger. Resending a
report, or reading and reconciling the run, books nothing more.

A run's expected charge counts as estimated from the run's start until its
report is booked: the model's weight times the task's remaining effort (at most
8 hours) when the model has a weight, else the account's default run charge. A report with unavailable
coverage or that cannot be converted, or no report within 30 minutes of the
run's end, books the expected charge as provisional and flags the run
(`unreported` or `unconvertible`); a later usable report books the difference
and clears the flag. Partial coverage books the larger of the converted amount
and the expected charge and flags the run `partial`. Simulated reports are
never charged.

Subscription accounts are measured by the agent instead of priced from reports:
a run counts the same weight-based estimate (else the account's default run
percent) as estimated until a quota measurement taken after it ends replaces
the estimate. The run is linked to the
measurements before and after it, and a run measured without other runs of
the account in between records a weight sample (weekly percent per hour). A
run with no measurement within 30 minutes of its end is flagged `unmeasured`.

## Model capacity

Each catalog model has a consumption weight per supplier account: quota units
per hour of planned work (percent of the weekly window, or money for API
accounts). It is learned from recorded usage, as the median of the model's last
10 samples once 3 exist: subscription runs measured on their own, and API runs
settled from a usage report (booked cost per run hour). An operator can enter a
weight with `PUT /api/supplier-accounts/{id}/models/{catalog_key}`
(`person_weight`, `default_target_utilization_percent`; null clears); it wins
until cleared, and the learned weight stays visible as the suggestion.

`GET /api/supplier-capacity` (filters `account_id`, `catalog_key`, `actor_id`)
returns, per model and per agent, the windows that apply to the model, the
smallest remainder among them, the weight with its source and sample count, and
the available units and hours (units divided by the weight). Subscription
agents share their account's remainder; an agent never sees more than its
account has left. Without an account or a measurement the capacity is
`unknown`; without a weight it is `learning`; neither reads as zero. Catalog
and binding reads include the same `capacity`. Planning readers see hours, not
money or weights.

`GET /api/supplier-accounts/{id}/runs` lists each run's charge: its estimate,
the measurements around it, the booked total, the basis and the flag. The
account read counts the flagged runs of the last 7 days.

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
