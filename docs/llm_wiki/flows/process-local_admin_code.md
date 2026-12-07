# local_admin_code

**Entry point:** `main` (`process`)
**Source:** [local_admin_code](../modules/local_admin_code.md)
**Modules touched:** [accepted_prerequisites](../modules/accepted_prerequisites.md), [admin_elevation](../modules/admin_elevation.md), [app_database](../modules/app_database.md), [authority](../modules/authority.md), and 12 more

**Complete modules touched:**

- [accepted_prerequisites](../modules/accepted_prerequisites.md)
- [admin_elevation](../modules/admin_elevation.md)
- [app_database](../modules/app_database.md)
- [authority](../modules/authority.md)
- [commands](../modules/commands.md)
- [config](../modules/config.md)
- [delivery_dependency_service](../modules/delivery_dependency_service.md)
- [discussion_service](../modules/discussion_service.md)
- [identity_service](../modules/identity_service.md)
- [local_admin_code](../modules/local_admin_code.md)
- [models_identity](../modules/models_identity.md)
- [models_outbound_webhook](../modules/models_outbound_webhook.md)
- [task_brief_service](../modules/task_brief_service.md)
- [task_reactivation_service](../modules/task_reactivation_service.md)
- [task_service](../modules/task_service.md)
- [time](../modules/time.md)

**Related modules:** [admin_elevation](../modules/admin_elevation.md), [app_database](../modules/app_database.md), [commands](../modules/commands.md), [config](../modules/config.md)

## Call sequence

> Static overview in presentation order, not runtime execution order. Arrows retain captured callers; representative internal continuations and boundary examples precede repeated helper detail.

<!-- Auto-generated from static call edges. Dashed arrows are external or unresolved calls. Reviewed runtime conditions and side effects belong in Behavior. -->
```mermaid
sequenceDiagram
    participant p0 as main
    participant p1 as _run
    participant p2 as build_parser
    participant p3 as get_settings
    participant p4 as issue
    participant p5 as command_transaction
    participant p6 as mint_local_admin_code
    participant p7 as now
    participant p8 as process_reactivation_checks
    participant p9 as DeliveryDependencyService.reconcile
    participant p10 as check_pending_prerequisites
    participant p11 as record
    participant p12 as DiscussionService.enqueue
    participant p13 as ReactivationService.evaluate_waiting
    participant p14 as _refuse_open_prerequisites
    participant p15 as DeliveryDependencyService.validate_cycles
    participant p16 as DiscussionService.recipient_authorized
    participant p17 as TaskService.reserve_task_version
    participant p18 as clear_execution_evidence
    participant p19 as close_database
    participant p20 as Settings
    participant p21 as current_command
    participant p22 as CommandState
    participant p23 as internal_authority
    participant p24 as LocalAdminCode
    participant p25 as DeliveryDependencyService
    participant p26 as code_digest
    participant p27 as DiscussionService
    participant p28 as ReactivationService
    participant p29 as asyncio.run
    participant p30 as build_parser().parse_args
    p0->>p1: _run
    p0->>p2: build_parser
    p1->>p3: get_settings
    p1->>p4: issue
    p4->>p5: command_transaction
    p4->>p6: mint_local_admin_code
    p6->>p7: now
    p5->>p8: process_reactivation_checks
    p5->>p9: DeliveryDependencyService.reconcile
    p5->>p10: check_pending_prerequisites
    p6->>p11: record
    p5->>p12: DiscussionService.enqueue
    p8->>p13: ReactivationService.evaluate_waiting
    p10->>p14: _refuse_open_prerequisites
    p9->>p15: DeliveryDependencyService.validate_cycles
    p12->>p16: DiscussionService.recipient_authorized
    p9->>p17: TaskService.reserve_task_version
    p9->>p18: clear_execution_evidence
    p1->>p19: close_database
    p3->>p20: Settings
    p5->>p21: current_command
    p5->>p22: CommandState
    p6->>p23: internal_authority
    p6->>p24: LocalAdminCode
    p5->>p25: DeliveryDependencyService
    p6->>p26: code_digest
    p5->>p27: DiscussionService
    p8->>p28: ReactivationService
    p0-->>p29: asyncio.run(_run(...))
    p0-->>p30: build_parser().parse_args(argv)
```

> Call sequence diagram shows 30 of 237 interactions; 207 omitted to keep the visualization within the 30-interaction and generated-diagram limits, with uncertain identities omitted rather than inferred.

> Captured boundary calls: external 1 of 55 (54 omitted); unresolved 1 of 125 (124 omitted). These counts cover the captured static trace.

Omitted captured detail, grouped by actual caller occurrence and target module:

| Caller | Parent step | Target module | Kind | Omitted interactions |
| --- | --- | --- | --- | --- |
| `backend/app/cli/local_admin_code.py:build_parser` | 3 | - | external | 1 |
| `backend/app/cli/local_admin_code.py:_run` | 6 | - | external | 4 |
| `backend/app/cli/local_admin_code.py:issue` | 11 | - | unresolved | 1 |
| `backend/app/commands.py:current_command` | 14 | - | external | 2 |
| `backend/app/commands.py:current_command` | 14 | - | unresolved | 1 |
| `backend/app/commands.py:command_transaction` | 13 | - | external | 4 |
| `backend/app/commands.py:command_transaction` | 13 | - | unresolved | 14 |
| `backend/app/services/task_reactivation_service.py:process_reactivation_checks` | 23 | - | external | 3 |
> Omission summary shows 8 of 54 groups; 46 further groups are not expanded here. Counts above include all omitted interactions.
> Detailed flow queries retain their own coverage and limits; omitted paths may execute at runtime.

> Trace truncated at the depth limit; deeper calls are omitted.

## Data flow

<!-- Auto-generated static analysis. Treat values and boundaries as best-effort hints, not runtime proof. -->

### Analysis coverage

**Effect analysis partially available.** Flow assembly and source effect analysis are separate; empty observations do not prove an empty handler body.

Source steps: 58; effect analysis evaluated: 42, partial: 0, unavailable: 16. Counts include steps omitted from the displayed trace.

Collector observations for 42 source steps with known totals: observed: 188, emitted: 188, omitted: 0. Unavailable totals are excluded.

- Callable record unavailable for one or more source steps; those steps have no represented callable body.
- Effect collector totals unavailable; observed counts cover captured records only.

| Step | Callable record | Effect analysis | Collector totals | Observed | Emitted | Omitted |
|---|---|---|---|---:|---:|---:|
| `main` | `available` | `evaluated` | `available` | `2` | `2` | `0` |
| `build_parser().parse_args` | `not_applicable` | `not_applicable` | `not_applicable` | — | — | — |
| `build_parser` | `available` | `evaluated` | `available` | `1` | `1` | `0` |
| `argparse.ArgumentParser` | `not_applicable` | `not_applicable` | `not_applicable` | — | — | — |
| `asyncio.run` | `not_applicable` | `not_applicable` | `not_applicable` | — | — | — |
| `_run` | `available` | `evaluated` | `available` | `10` | `10` | `0` |
| `get_settings` | `available` | `evaluated` | `available` | `1` | `1` | `0` |
| `Settings` | `unavailable` | `unavailable` | `unavailable` | — | — | — |
| `print` | `not_applicable` | `not_applicable` | `not_applicable` | — | — | — |
| `print` | `not_applicable` | `not_applicable` | `not_applicable` | — | — | — |
| `issue` | `available` | `evaluated` | `available` | `2` | `2` | `0` |
| `session_factory` | `not_applicable` | `not_applicable` | `not_applicable` | — | — | — |

```mermaid
flowchart LR
    s1["1. main"]
    s2["2. build_parser().parse_args"]
    s3["3. build_parser"]
    s4["4. argparse.ArgumentParser"]
    s5["5. asyncio.run"]
    s6["6. _run"]
    s7["7. get_settings"]
    s8["8. Settings"]
    s9["9. print"]
    s10["10. print"]
    s11["11. issue"]
    s12["12. session_factory"]
    s1 -. "build_parser().parse_args(argv)" .-> s2
    s1 -->|"build_parser(data not statically known)"| s3
    s3 -. "argparse.ArgumentParser(…)" .-> s4
    s1 -. "asyncio.run(_run(...))" .-> s5
    s1 -->|"_run(data not statically known)"| s6
    s6 -->|"get_settings(data not statically known)"| s7
    s7 -->|"Settings(data not statically known)"| s8
    s6 -. "print(…)" .-> s9
    s6 -. "print(..., file=sys.stderr)" .-> s10
    s6 -->|"issue(data not statically known)"| s11
    s11 -. "session_factory(data not statically known)" .-> s12
    b0["output print"]
    s6 -. "output print" .-> b0
    b1["output print"]
    s6 -. "output print" .-> b1
    b2["output print"]
    s6 -. "output print" .-> b2
    b3["output print"]
    s6 -. "output print" .-> b3
    click s1 "../modules/local_admin_code.md"
    click s3 "../modules/local_admin_code.md"
    click s6 "../modules/local_admin_code.md"
    click s7 "../modules/config.md"
    click s8 "../modules/config.md"
    click s11 "../modules/local_admin_code.md"
    classDef boundary stroke:#b45309,stroke-dasharray: 4 2
    class b0 boundary
    class b1 boundary
    class b2 boundary
    class b3 boundary
```

### Step data

| Step | Inputs | Reads | Writes | Returns |
|---|---|---|---|---|
| `main` | `argv: Optional[list[str]]` | - | - | `asyncio.run(...)` |
| `build_parser().parse_args` | - | - | - | - |
| `build_parser` | - | - | - | `argparse.ArgumentParser(...)` |
| `argparse.ArgumentParser` | - | - | - | - |
| `asyncio.run` | - | - | - | - |
| `_run` | - | `sys`, `sys`, `sys` | - | `2`, `2`, `0` |
| `get_settings` | - | - | - | `Settings(...)` |
| `Settings` | - | - | - | - |
| `print` | - | - | - | - |
| `print` | - | - | - | - |
| `issue` | `session_factory` | - | - | `...` |
| `session_factory` | - | - | - | - |

### Call data

| From | To | Line | Call |
|---|---|---:|---|
| main | build_parser().parse_args | 57 | `build_parser().parse_args(argv)` |
| main | build_parser | 57 | `build_parser(data not statically known)` |
| build_parser | argparse.ArgumentParser | 19 | `argparse.ArgumentParser(prog='python -m app.cli.local_admin_code', description="Print a single-use code that confirms this trusted-local workspace's browser as admin.")` |
| main | asyncio.run | 58 | `asyncio.run(_run(...))` |
| main | _run | 58 | `_run(data not statically known)` |
| _run | get_settings | 37 | `get_settings(data not statically known)` |
| get_settings | Settings | 566 | `Settings(data not statically known)` |
| _run | print | 39 | `print('Local admin codes apply only with WORKCHORD_AUTH_MODE=trusted_local. In a managed workspace an owner grants admin access to a signed-in person.', file=sys.stderr)` |
| _run | print | 43 | `print(..., file=sys.stderr)` |
| _run | issue | 47 | `issue(data not statically known)` |
| issue | session_factory | 31 | `session_factory(data not statically known)` |

### Boundary effects

| Kind | Target | Step | Line |
|---|---|---|---:|
| output | `print` | `_run` | 39 |
| output | `print` | `_run` | 43 |
| output | `print` | `_run` | 50 |
| output | `print` | `_run` | 51 |

### Static analysis gaps

| Kind | Step | Target | Line |
|---|---|---|---:|
| unresolved_call | `main` | `build_parser().parse_args` | 57 |
| external_call | `build_parser` | `argparse.ArgumentParser` | 19 |
| external_call | `main` | `asyncio.run` | 58 |
| unresolved_call | `issue` | `session_factory` | 31 |
| step_limit | `main` | `first 12 steps` | 0 |
| truncated_flow | `main` | `depth limit` | 0 |

## Behavior

`python -m app.cli.local_admin_code` runs on the server machine (or through `docker compose exec`); holding its output proves access to that machine. It exits with status 2 unless `WORKCHORD_AUTH_MODE=trusted_local` and maintenance mode is off. It deletes used and expired codes, stores the SHA-256 digest of a new eight-character code (an alphabet without 0/O and 1/I/L), records an `admin_elevation_started` audit row with `via: server_command`, prints the code on stdout and its five-minute, single-use expiry on stderr. No HTTP route mints codes; the browser redeems one at `POST /api/auth/local-admin/confirm`.
