# start_demo_workspace

**Entry point:** `main` (`process`)
**Source:** [start_demo_workspace](../modules/start_demo_workspace.md)
**Modules touched:** [start_demo_workspace](../modules/start_demo_workspace.md)

**Related modules:** [demo_mode](../modules/demo_mode.md)

## Call sequence

> Static overview in presentation order, not runtime execution order. Arrows retain captured callers; representative internal continuations and boundary examples precede repeated helper detail.

<!-- Auto-generated from static call edges. Dashed arrows are external or unresolved calls. Reviewed runtime conditions and side effects belong in Behavior. -->
```mermaid
sequenceDiagram
    participant p0 as main
    participant p1 as reexec_in_backend_environment
    participant p2 as launch_demo
    participant p3 as run_setup
    participant p4 as wait_ready
    participant p5 as issue_local_admin_code
    participant p6 as admin_code_instructions
    participant p7 as run_startup_command
    participant p8 as local_admin_code_shell_command
    participant p9 as reserve_ports
    participant p10 as backend_command
    participant p11 as StopRequest
    participant p12 as find_uv
    participant p13 as StopRequest.check_startup
    participant p14 as demo_environment
    participant p15 as run_directory
    participant p16 as credentials_directory
    participant p17 as monitor
    participant p18 as StopRequest.is_set
    participant p19 as stop_children
    participant p20 as local_admin_code_command
    participant p21 as local_admin_code_environment
    participant p22 as require_running
    participant p23 as probe_ready
    participant p24 as argparse.ArgumentParser
    participant p25 as parser.add_argument
    participant p26 as __doc__.splitlines
    participant p27 as parser.parse_args
    p0->>p1: reexec_in_backend_environment
    p0->>p2: launch_demo
    p2->>p3: run_setup
    p2->>p4: wait_ready
    p2->>p5: issue_local_admin_code
    p2->>p6: admin_code_instructions
    p3->>p7: run_startup_command
    p6->>p8: local_admin_code_shell_command
    p2->>p9: reserve_ports
    p1->>p10: backend_command
    p2->>p11: StopRequest
    p1->>p12: find_uv
    p2->>p13: StopRequest.check_startup
    p2->>p14: demo_environment
    p2->>p15: run_directory
    p2->>p16: credentials_directory
    p2->>p17: monitor
    p2->>p18: StopRequest.is_set
    p2->>p19: stop_children
    p5->>p20: local_admin_code_command
    p5->>p21: local_admin_code_environment
    p4->>p22: require_running
    p4->>p23: probe_ready
    p0-->>p24: argparse.ArgumentParser(description=...)
    p0-->>p25: parser.add_argument('--backend-port', type=int, default=8001)
    p0-->>p26: __doc__.splitlines
    p0-->>p25: parser.add_argument('--frontend-port', type=int, default=5173)
    p0-->>p25: parser.add_argument('--no-frontend', action='store_true', help='Run only the backend.')
    p0-->>p25: parser.add_argument('--data-dir', type=Path, help='Use this new, empty directory and keep it default is a temporary one removed on exit.')
    p0-->>p27: parser.parse_args
```

> Call sequence diagram shows 30 of 186 interactions; 156 omitted to keep the visualization within the 30-interaction and generated-diagram limits, with uncertain identities omitted rather than inferred.

> Captured boundary calls: external 2 of 79 (77 omitted); unresolved 5 of 72 (67 omitted). These counts cover the captured static trace.

Omitted captured detail, grouped by actual caller occurrence and target module:

| Caller | Parent step | Target module | Kind | Omitted interactions |
| --- | --- | --- | --- | --- |
| `scripts/demo/start_demo_workspace.py:main` | 1 | - | unresolved | 4 |
| `scripts/demo/start_demo_workspace.py:reexec_in_backend_environment` | 13 | - | external | 5 |
| `scripts/demo/start_demo_workspace.py:reexec_in_backend_environment` | 13 | - | unresolved | 3 |
| `scripts/demo/start_demo_workspace.py:backend_command` | 16 | - | external | 1 |
| `scripts/demo/start_demo_workspace.py:find_uv` | 21 | - | external | 4 |
| `scripts/demo/start_demo_workspace.py:find_uv` | 21 | - | unresolved | 1 |
| `scripts/demo/start_demo_workspace.py:main` | 1 | - | external | 1 |
| `scripts/demo/start_demo_workspace.py:reserve_ports` | 32 | - | unresolved | 3 |
> Omission summary shows 8 of 38 groups; 30 further groups are not expanded here. Counts above include all omitted interactions.
> Detailed flow queries retain their own coverage and limits; omitted paths may execute at runtime.

## Data flow

<!-- Auto-generated static analysis. Treat values and boundaries as best-effort hints, not runtime proof. -->

### Analysis coverage

**Effect analysis partially available.** Flow assembly and source effect analysis are separate; empty observations do not prove an empty handler body.

Source steps: 36; effect analysis evaluated: 35, partial: 1, unavailable: 0. Counts include steps omitted from the displayed trace.

Collector observations for 36 source steps with known totals: observed: 196, emitted: 183, omitted: 13. Unavailable totals are excluded.

- Effect collector omitted observations before flow assembly; displayed effects are partial.

| Step | Callable record | Effect analysis | Collector totals | Observed | Emitted | Omitted |
|---|---|---|---|---:|---:|---:|
| `main` | `available` | `evaluated` | `available` | `5` | `5` | `0` |
| `argparse.ArgumentParser` | `not_applicable` | `not_applicable` | `not_applicable` | — | — | — |
| `__doc__.splitlines` | `not_applicable` | `not_applicable` | `not_applicable` | — | — | — |
| `parser.add_argument` | `not_applicable` | `not_applicable` | `not_applicable` | — | — | — |
| `parser.add_argument` | `not_applicable` | `not_applicable` | `not_applicable` | — | — | — |
| `parser.add_argument` | `not_applicable` | `not_applicable` | `not_applicable` | — | — | — |
| `parser.add_argument` | `not_applicable` | `not_applicable` | `not_applicable` | — | — | — |
| `parser.parse_args` | `not_applicable` | `not_applicable` | `not_applicable` | — | — | — |
| `parser.error` | `not_applicable` | `not_applicable` | `not_applicable` | — | — | — |
| `ports.items (scripts/demo/start_demo_workspace.py:main)` | `not_applicable` | `not_applicable` | `not_applicable` | — | — | — |
| `parser.error` | `not_applicable` | `not_applicable` | `not_applicable` | — | — | — |
| `parser.error` | `not_applicable` | `not_applicable` | `not_applicable` | — | — | — |

```mermaid
flowchart LR
    s1["1. main"]
    s2["2. argparse.ArgumentParser"]
    s3["3. __doc__.splitlines"]
    s4["4. parser.add_argument"]
    s5["5. parser.add_argument"]
    s6["6. parser.add_argument"]
    s7["7. parser.add_argument"]
    s8["8. parser.parse_args"]
    s9["9. parser.error"]
    s10["10. ports.items (scripts/demo/start_demo_workspace.py:main)"]
    s11["11. parser.error"]
    s12["12. parser.error"]
    s1 -. "argparse.ArgumentParser(description=...)" .-> s2
    s1 -. "__doc__.splitlines(data not statically known)" .-> s3
    s1 -. "parser.add_argument('--backend-port', type=int, default=8001)" .-> s4
    s1 -. "parser.add_argument('--frontend-port', type=int, default=5173)" .-> s5
    s1 -. "parser.add_argument('--no-frontend', action='store_true', help='Run only the backend.')" .-> s6
    s1 -. "parser.add_argument('--data-dir', type=Path, help='Use this new, empty directory and keep it; default is a temporary one removed on exit.')" .-> s7
    s1 -. "parser.parse_args(data not statically known)" .-> s8
    s1 -. "parser.error('--backend-port and --frontend-port must be different')" .-> s9
    s1 -. "ports.items (scripts/demo/start_demo_workspace.py:main)(data not statically known)" .-> s10
    s1 -. "parser.error(...)" .-> s11
    s1 -. "parser.error('The demo launcher requires POSIX socket inheritance.')" .-> s12
    click s1 "../modules/start_demo_workspace.md"
```

### Step data

| Step | Inputs | Reads | Writes | Returns |
|---|---|---|---|---|
| `main` | - | `Path`, `os`, `sys` | `ports[...]` | `launch_demo(...)` |
| `argparse.ArgumentParser` | - | - | - | - |
| `__doc__.splitlines` | - | - | - | - |
| `parser.add_argument` | - | - | - | - |
| `parser.add_argument` | - | - | - | - |
| `parser.add_argument` | - | - | - | - |
| `parser.add_argument` | - | - | - | - |
| `parser.parse_args` | - | - | - | - |
| `parser.error` | - | - | - | - |
| `ports.items (scripts/demo/start_demo_workspace.py:main)` | - | - | - | - |
| `parser.error` | - | - | - | - |
| `parser.error` | - | - | - | - |

### Call data

| From | To | Line | Call |
|---|---|---:|---|
| main | argparse.ArgumentParser | 383 | `argparse.ArgumentParser(description=...)` |
| main | __doc__.splitlines | 383 | `__doc__.splitlines(data not statically known)` |
| main | parser.add_argument | 384 | `parser.add_argument('--backend-port', type=int, default=8001)` |
| main | parser.add_argument | 385 | `parser.add_argument('--frontend-port', type=int, default=5173)` |
| main | parser.add_argument | 386 | `parser.add_argument('--no-frontend', action='store_true', help='Run only the backend.')` |
| main | parser.add_argument | 387 | `parser.add_argument('--data-dir', type=Path, help='Use this new, empty directory and keep it; default is a temporary one removed on exit.')` |
| main | parser.parse_args | 388 | `parser.parse_args(data not statically known)` |
| main | parser.error | 394 | `parser.error('--backend-port and --frontend-port must be different')` |
| main | ports.items (scripts/demo/start_demo_workspace.py:main) | 395 | `ports.items(data not statically known)` |
| main | parser.error | 397 | `parser.error(...)` |
| main | parser.error | 399 | `parser.error('The demo launcher requires POSIX socket inheritance.')` |

### Boundary effects

*No boundary-effect observations were captured in this static trace.*

### Static analysis gaps

| Kind | Step | Target | Line |
|---|---|---|---:|
| external_call | `main` | `argparse.ArgumentParser` | 383 |
| external_call | `main` | `__doc__.splitlines` | 383 |
| unresolved_call | `main` | `parser.add_argument` | 384 |
| unresolved_call | `main` | `parser.add_argument` | 385 |
| unresolved_call | `main` | `parser.add_argument` | 386 |
| unresolved_call | `main` | `parser.add_argument` | 387 |
| unresolved_call | `main` | `parser.parse_args` | 388 |
| unresolved_call | `main` | `parser.error` | 394 |
| unresolved_call | `main` | `ports.items` | 395 |
| unresolved_call | `main` | `parser.error` | 397 |
| unresolved_call | `main` | `parser.error` | 399 |
| step_limit | `main` | `first 12 steps` | 0 |

## Behavior

This flow starts at `main` and is classified as `process`. The generated call and data-flow sections are bounded static projections; runtime conditions and side effects require source-level confirmation.
