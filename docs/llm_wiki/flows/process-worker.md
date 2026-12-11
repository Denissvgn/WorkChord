# worker

**Entry point:** `main` (`process`)
**Source:** [worker](../modules/worker.md)
**Modules touched:** [app_authority](../modules/app_authority.md), [app_database](../modules/app_database.md), [app_maintenance](../modules/app_maintenance.md), [commands](../modules/commands.md), and 10 more

**Complete modules touched:**

- [app_authority](../modules/app_authority.md)
- [app_database](../modules/app_database.md)
- [app_maintenance](../modules/app_maintenance.md)
- [commands](../modules/commands.md)
- [config](../modules/config.md)
- [database_runtime](../modules/database_runtime.md)
- [demo_mode](../modules/demo_mode.md)
- [discussion_service](../modules/discussion_service.md)
- [observability](../modules/observability.md)
- [outbound_webhook_service](../modules/outbound_webhook_service.md)
- [task_reactivation_service](../modules/task_reactivation_service.md)
- [time](../modules/time.md)
- [upgrade_service](../modules/upgrade_service.md)
- [worker](../modules/worker.md)

**Related modules:** [app_database](../modules/app_database.md), [config](../modules/config.md), [outbound_webhook_service](../modules/outbound_webhook_service.md), [runtime_telemetry](../modules/runtime_telemetry.md), and 1 more

**Complete related modules:**

- [app_database](../modules/app_database.md)
- [config](../modules/config.md)
- [outbound_webhook_service](../modules/outbound_webhook_service.md)
- [runtime_telemetry](../modules/runtime_telemetry.md)
- [task_reactivation_service](../modules/task_reactivation_service.md)

## Call sequence

> Static overview in presentation order, not runtime execution order. Arrows retain captured callers; representative internal continuations and boundary examples precede repeated helper detail.

<!-- Auto-generated from static call edges. Dashed arrows are external or unresolved calls. Reviewed runtime conditions and side effects belong in Behavior. -->
```mermaid
sequenceDiagram
    participant p0 as main
    participant p1 as _run
    participant p2 as build_parser
    participant p3 as WorkerLogFormatter
    participant p4 as get_settings
    participant p5 as init_db
    participant p6 as run_due_outbound_delivery_jobs
    participant p7 as outbound_delivery_worker_loop
    participant p8 as postponement_check_loop
    participant p9 as assert_database_current
    participant p10 as require_background_writes_enabled
    participant p11 as run_due_postponement_checks
    participant p12 as OutboundWebhookService.run_due_jobs
    participant p13 as assert_demo_database
    participant p14 as delivery_queue_snapshot
    participant p15 as inspect_database
    participant p16 as OutboundWebhookService.claim_due_deliveries
    participant p17 as OutboundWebhookService.process_claimed_delivery
    participant p18 as ReactivationService.run_date_check
    participant p19 as _inspect_database_connection
    participant p20 as _sync_engine
    participant p21 as OutboundWebhookService._claim_due_postgresql
    participant p22 as ReactivationService._due
    participant p23 as commit_or_flush
    participant p24 as OutboundWebhookService._attempt_delivery
    participant p25 as ReactivationService.evaluate_one
    participant p26 as OutboundWebhookService._claim_delivery_id
    participant p27 as _run_operation
    participant p28 as close_database
    participant p29 as logging.StreamHandler
    participant p30 as build_parser().parse_args
    p0->>p1: _run
    p0->>p2: build_parser
    p0->>p3: WorkerLogFormatter
    p1->>p4: get_settings
    p1->>p5: init_db
    p1->>p6: run_due_outbound_delivery_jobs
    p1->>p7: outbound_delivery_worker_loop
    p1->>p8: postponement_check_loop
    p5->>p9: assert_database_current
    p6->>p10: require_background_writes_enabled
    p8->>p11: run_due_postponement_checks
    p6->>p12: OutboundWebhookService.run_due_jobs
    p5->>p13: assert_demo_database
    p6->>p14: delivery_queue_snapshot
    p9->>p15: inspect_database
    p12->>p16: OutboundWebhookService.claim_due_deliveries
    p12->>p17: OutboundWebhookService.process_claimed_delivery
    p11->>p18: ReactivationService.run_date_check
    p15->>p19: _inspect_database_connection
    p15->>p20: _sync_engine
    p16->>p21: OutboundWebhookService._claim_due_postgresql
    p18->>p22: ReactivationService._due
    p17->>p23: commit_or_flush
    p17->>p24: OutboundWebhookService._attempt_delivery
    p18->>p25: ReactivationService.evaluate_one
    p16->>p26: OutboundWebhookService._claim_delivery_id
    p1->>p27: _run_operation
    p1->>p28: close_database
    p0-->>p29: logging.StreamHandler
    p0-->>p30: build_parser().parse_args(argv)
```

> Call sequence diagram shows 30 of 226 interactions; 196 omitted to keep the visualization within the 30-interaction and generated-diagram limits, with uncertain identities omitted rather than inferred.

> Captured boundary calls: external 1 of 54 (53 omitted); unresolved 1 of 98 (97 omitted). These counts cover the captured static trace.

Omitted captured detail, grouped by actual caller occurrence and target module:

| Caller | Parent step | Target module | Kind | Omitted interactions |
| --- | --- | --- | --- | --- |
| `backend/app/cli/worker.py:build_parser` | 3 | - | external | 1 |
| `backend/app/cli/worker.py:build_parser` | 3 | - | unresolved | 1 |
| `backend/app/cli/worker.py:main` | 1 | - | unresolved | 2 |
| `backend/app/cli/worker.py:main` | 1 | - | external | 3 |
| `backend/app/config.py:get_settings` | 14 | [backend/app/config.py](../modules/config.md) | internal | 1 |
| `backend/app/cli/worker.py:_run` | 13 | - | external | 7 |
| `backend/app/services/upgrade_service.py:_inspect_database_connection` | 22 | - | external | 4 |
| `backend/app/services/upgrade_service.py:_inspect_database_connection` | 22 | - | unresolved | 1 |
> Omission summary shows 8 of 76 groups; 68 further groups are not expanded here. Counts above include all omitted interactions.
> Detailed flow queries retain their own coverage and limits; omitted paths may execute at runtime.

> Trace truncated at the depth limit; deeper calls are omitted.

## Data flow

<!-- Auto-generated static analysis. Treat values and boundaries as best-effort hints, not runtime proof. -->

### Analysis coverage

**Effect analysis partially available.** Flow assembly and source effect analysis are separate; empty observations do not prove an empty handler body.

Source steps: 75; effect analysis evaluated: 64, partial: 1, unavailable: 10. Counts include steps omitted from the displayed trace.

Collector observations for 65 source steps with known totals: observed: 268, emitted: 253, omitted: 15. Unavailable totals are excluded.

- Callable record unavailable for one or more source steps; those steps have no represented callable body.
- Effect collector omitted observations before flow assembly; displayed effects are partial.
- Effect collector totals unavailable; observed counts cover captured records only.

| Step | Callable record | Effect analysis | Collector totals | Observed | Emitted | Omitted |
|---|---|---|---|---:|---:|---:|
| `main` | `available` | `evaluated` | `available` | `6` | `6` | `0` |
| `build_parser().parse_args` | `not_applicable` | `not_applicable` | `not_applicable` | — | — | — |
| `build_parser` | `available` | `evaluated` | `available` | `1` | `1` | `0` |
| `argparse.ArgumentParser` | `not_applicable` | `not_applicable` | `not_applicable` | — | — | — |
| `parser.add_argument` | `not_applicable` | `not_applicable` | `not_applicable` | — | — | — |
| `logging.StreamHandler` | `not_applicable` | `not_applicable` | `not_applicable` | — | — | — |
| `handler.setFormatter` | `not_applicable` | `not_applicable` | `not_applicable` | — | — | — |
| `WorkerLogFormatter` | `unavailable` | `unavailable` | `unavailable` | — | — | — |
| `logging.basicConfig` | `not_applicable` | `not_applicable` | `not_applicable` | — | — | — |
| `logging.getLogger(…).setLevel` | `not_applicable` | `not_applicable` | `not_applicable` | — | — | — |
| `logging.getLogger` | `not_applicable` | `not_applicable` | `not_applicable` | — | — | — |
| `asyncio.run` | `not_applicable` | `not_applicable` | `not_applicable` | — | — | — |

```mermaid
flowchart LR
    s1["1. main"]
    s2["2. build_parser().parse_args"]
    s3["3. build_parser"]
    s4["4. argparse.ArgumentParser"]
    s5["5. parser.add_argument"]
    s6["6. logging.StreamHandler"]
    s7["7. handler.setFormatter"]
    s8["8. WorkerLogFormatter"]
    s9["9. logging.basicConfig"]
    s10["10. logging.getLogger(…).setLevel"]
    s11["11. logging.getLogger"]
    s12["12. asyncio.run"]
    s1 -. "build_parser().parse_args(argv)" .-> s2
    s1 -->|"build_parser(data not statically known)"| s3
    s3 -. "argparse.ArgumentParser(description='Run the WorkChord durable delivery worker.')" .-> s4
    s3 -. "parser.add_argument('--once', action='store_true', help='Process one bounded batch and exit.')" .-> s5
    s1 -. "logging.StreamHandler(data not statically known)" .-> s6
    s1 -. "handler.setFormatter(WorkerLogFormatter(...))" .-> s7
    s1 -->|"WorkerLogFormatter(data not statically known)"| s8
    s1 -. "logging.basicConfig(level=logging.WARNING, handlers=[...])" .-> s9
    s1 -. "logging.getLogger(…).setLevel(logging.INFO)" .-> s10
    s1 -. "logging.getLogger('app')" .-> s11
    s1 -. "asyncio.run(_run(...))" .-> s12
    b0["logging logging.StreamHandler"]
    s1 -. "logging logging.StreamHandler" .-> b0
    b1["logging logging.basicConfig"]
    s1 -. "logging logging.basicConfig" .-> b1
    click s1 "../modules/worker.md"
    click s3 "../modules/worker.md"
    click s8 "../modules/worker.md"
    classDef boundary stroke:#b45309,stroke-dasharray: 4 2
    class b0 boundary
    class b1 boundary
```

### Step data

| Step | Inputs | Reads | Writes | Returns |
|---|---|---|---|---|
| `main` | `argv: Optional[list[str]]` | `logging`, `logging` | - | `asyncio.run(...)` |
| `build_parser().parse_args` | - | - | - | - |
| `build_parser` | - | - | - | `parser` |
| `argparse.ArgumentParser` | - | - | - | - |
| `parser.add_argument` | - | - | - | - |
| `logging.StreamHandler` | - | - | - | - |
| `handler.setFormatter` | - | - | - | - |
| `WorkerLogFormatter` | - | - | - | - |
| `logging.basicConfig` | - | - | - | - |
| `logging.getLogger(…).setLevel` | - | - | - | - |
| `logging.getLogger` | - | - | - | - |
| `asyncio.run` | - | - | - | - |

### Call data

| From | To | Line | Call |
|---|---|---:|---|
| main | build_parser().parse_args | 110 | `build_parser().parse_args(argv)` |
| main | build_parser | 110 | `build_parser(data not statically known)` |
| build_parser | argparse.ArgumentParser | 50 | `argparse.ArgumentParser(description='Run the WorkChord durable delivery worker.')` |
| build_parser | parser.add_argument | 53 | `parser.add_argument('--once', action='store_true', help='Process one bounded batch and exit.')` |
| main | logging.StreamHandler | 111 | `logging.StreamHandler(data not statically known)` |
| main | handler.setFormatter | 112 | `handler.setFormatter(WorkerLogFormatter(...))` |
| main | WorkerLogFormatter | 112 | `WorkerLogFormatter(data not statically known)` |
| main | logging.basicConfig | 113 | `logging.basicConfig(level=logging.WARNING, handlers=[...])` |
| main | logging.getLogger(…).setLevel | 114 | `logging.getLogger('app').setLevel(logging.INFO)` |
| main | logging.getLogger | 114 | `logging.getLogger('app')` |
| main | asyncio.run | 115 | `asyncio.run(_run(...))` |

### Boundary effects

| Kind | Target | Step | Line |
|---|---|---|---:|
| logging | `logging.StreamHandler` | `main` | 111 |
| logging | `logging.basicConfig` | `main` | 113 |

### Static analysis gaps

| Kind | Step | Target | Line |
|---|---|---|---:|
| unresolved_call | `main` | `build_parser().parse_args` | 110 |
| external_call | `build_parser` | `argparse.ArgumentParser` | 50 |
| unresolved_call | `build_parser` | `parser.add_argument` | 53 |
| unresolved_call | `main` | `handler.setFormatter` | 112 |
| unresolved_call | `main` | `logging.getLogger('app').setLevel` | 114 |
| external_call | `main` | `logging.getLogger` | 114 |
| external_call | `main` | `asyncio.run` | 115 |
| step_limit | `main` | `first 12 steps` | 0 |
| truncated_flow | `main` | `depth limit` | 0 |

## Behavior

This flow starts at `main` and is classified as `process`. The generated call and data-flow sections are bounded static projections; runtime conditions and side effects require source-level confirmation.
