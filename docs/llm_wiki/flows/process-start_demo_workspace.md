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
    participant p3 as reserved_ports
    participant p4 as run_setup
    participant p5 as wait_ready
    participant p6 as issue_local_admin_code
    participant p7 as admin_code_instructions
    participant p8 as run_startup_command
    participant p9 as local_admin_code_shell_command
    participant p10 as reserve_ports
    participant p11 as backend_command
    participant p12 as StopRequest
    participant p13 as find_uv
    participant p14 as StopRequest.check_startup
    participant p15 as demo_environment
    participant p16 as run_directory
    participant p17 as credentials_directory
    participant p18 as own_frontend_instructions
    participant p19 as monitor
    participant p20 as StopRequest.is_set
    participant p21 as stop_children
    participant p22 as local_admin_code_command
    participant p23 as local_admin_code_environment
    participant p24 as require_running
    participant p25 as probe_ready
    participant p26 as argparse.ArgumentParser
    participant p27 as parser.add_argument
    participant p28 as __doc__.splitlines
    p0->>p1: reexec_in_backend_environment
    p0->>p2: launch_demo
    p0->>p3: reserved_ports
    p2->>p4: run_setup
    p2->>p5: wait_ready
    p2->>p6: issue_local_admin_code
    p2->>p7: admin_code_instructions
    p4->>p8: run_startup_command
    p7->>p9: local_admin_code_shell_command
    p2->>p10: reserve_ports
    p1->>p11: backend_command
    p2->>p12: StopRequest
    p1->>p13: find_uv
    p2->>p14: StopRequest.check_startup
    p2->>p15: demo_environment
    p2->>p16: run_directory
    p2->>p17: credentials_directory
    p2->>p18: own_frontend_instructions
    p2->>p19: monitor
    p2->>p20: StopRequest.is_set
    p2->>p21: stop_children
    p6->>p22: local_admin_code_command
    p6->>p23: local_admin_code_environment
    p5->>p24: require_running
    p5->>p25: probe_ready
    p0-->>p26: argparse.ArgumentParser(description=...)
    p0-->>p27: parser.add_argument('--backend-port', type=int, default=8001, help='Port of the API default (default)s.')
    p0-->>p28: __doc__.splitlines
    p0-->>p27: parser.add_argument('--frontend-port', type=int, default=5173, help='Port of the frontend, also of your own one with --no-frontend default (default)s.')
    p0-->>p27: parser.add_argument('--no-frontend', action='store_true', help='Run only the backend.')
```

> Call sequence diagram shows 30 of 206 interactions; 176 omitted to keep the visualization within the 30-interaction and generated-diagram limits, with uncertain identities omitted rather than inferred.

> Captured boundary calls: external 2 of 91 (89 omitted); unresolved 3 of 78 (75 omitted). These counts cover the captured static trace.

Omitted captured detail, grouped by actual caller occurrence and target module:

| Caller | Parent step | Target module | Kind | Omitted interactions |
| --- | --- | --- | --- | --- |
| `scripts/demo/start_demo_workspace.py:main` | 1 | - | unresolved | 7 |
| `scripts/demo/start_demo_workspace.py:reserved_ports` | 9 | - | unresolved | 4 |
| `scripts/demo/start_demo_workspace.py:reserved_ports` | 9 | - | external | 6 |
| `scripts/demo/start_demo_workspace.py:main` | 1 | - | external | 3 |
| `scripts/demo/start_demo_workspace.py:reexec_in_backend_environment` | 27 | - | external | 5 |
| `scripts/demo/start_demo_workspace.py:reexec_in_backend_environment` | 27 | - | unresolved | 3 |
| `scripts/demo/start_demo_workspace.py:backend_command` | 30 | - | external | 1 |
| `scripts/demo/start_demo_workspace.py:find_uv` | 35 | - | external | 4 |
> Omission summary shows 8 of 42 groups; 34 further groups are not expanded here. Counts above include all omitted interactions.
> Detailed flow queries retain their own coverage and limits; omitted paths may execute at runtime.

## Data flow

<!-- Auto-generated static analysis. Treat values and boundaries as best-effort hints, not runtime proof. -->

### Analysis coverage

**Effect analysis partially available.** Flow assembly and source effect analysis are separate; empty observations do not prove an empty handler body.

Source steps: 38; effect analysis evaluated: 37, partial: 1, unavailable: 0. Counts include steps omitted from the displayed trace.

Collector observations for 38 source steps with known totals: observed: 212, emitted: 197, omitted: 15. Unavailable totals are excluded.

- Effect collector omitted observations before flow assembly; displayed effects are partial.

| Step | Callable record | Effect analysis | Collector totals | Observed | Emitted | Omitted |
|---|---|---|---|---:|---:|---:|
| `main` | `available` | `evaluated` | `available` | `9` | `9` | `0` |
| `argparse.ArgumentParser` | `not_applicable` | `not_applicable` | `not_applicable` | — | — | — |
| `__doc__.splitlines` | `not_applicable` | `not_applicable` | `not_applicable` | — | — | — |
| `parser.add_argument` | `not_applicable` | `not_applicable` | `not_applicable` | — | — | — |
| `parser.add_argument` | `not_applicable` | `not_applicable` | `not_applicable` | — | — | — |
| `parser.add_argument` | `not_applicable` | `not_applicable` | `not_applicable` | — | — | — |
| `parser.add_argument` | `not_applicable` | `not_applicable` | `not_applicable` | — | — | — |
| `parser.parse_args` | `not_applicable` | `not_applicable` | `not_applicable` | — | — | — |
| `reserved_ports` | `available` | `evaluated` | `available` | `4` | `4` | `0` |
| `value.strip` | `not_applicable` | `not_applicable` | `not_applicable` | — | — | — |
| `set` | `not_applicable` | `not_applicable` | `not_applicable` | — | — | — |
| `set` | `not_applicable` | `not_applicable` | `not_applicable` | — | — | — |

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
    s9["9. reserved_ports"]
    s10["10. value.strip"]
    s11["11. set"]
    s12["12. set"]
    s1 -. "argparse.ArgumentParser(description=...)" .-> s2
    s1 -. "__doc__.splitlines(data not statically known)" .-> s3
    s1 -. "parser.add_argument('--backend-port', type=int, default=8001, help='Port of the API; default %(default)s.')" .-> s4
    s1 -. "parser.add_argument('--frontend-port', type=int, default=5173, help='Port of the frontend, also of your own one with --no-frontend; default %(default)s.')" .-> s5
    s1 -. "parser.add_argument('--no-frontend', action='store_true', help='Run only the backend.')" .-> s6
    s1 -. "parser.add_argument('--data-dir', type=Path, help='Use this new, empty directory and keep it; default is a temporary one removed on exit.')" .-> s7
    s1 -. "parser.parse_args(data not statically known)" .-> s8
    s1 -->|"reserved_ports(os.environ.get(...))"| s9
    s9 -. "value.strip(data not statically known)" .-> s10
    s9 -. "set(data not statically known)" .-> s11
    s9 -. "set(data not statically known)" .-> s12
    b0["environment_read os.environ.get"]
    s1 -. "environment_read os.environ.get" .-> b0
    b1["mutation ports.add"]
    s9 -. "mutation ports.add" .-> b1
    click s1 "../modules/start_demo_workspace.md"
    click s9 "../modules/start_demo_workspace.md"
    classDef boundary stroke:#b45309,stroke-dasharray: 4 2
    class b0 boundary
    class b1 boundary
```

### Step data

| Step | Inputs | Reads | Writes | Returns |
|---|---|---|---|---|
| `main` | - | `Path`, `RESERVED_PORTS_VARIABLE`, `RESERVED_PORTS_VARIABLE`, `RESERVED_PORTS_VARIABLE`, `os`, `sys` | `ports[...]` | `launch_demo(...)` |
| `argparse.ArgumentParser` | - | - | - | - |
| `__doc__.splitlines` | - | - | - | - |
| `parser.add_argument` | - | - | - | - |
| `parser.add_argument` | - | - | - | - |
| `parser.add_argument` | - | - | - | - |
| `parser.add_argument` | - | - | - | - |
| `parser.parse_args` | - | - | - | - |
| `reserved_ports` | `value: str` | - | - | `set(...)`, `ports` |
| `value.strip` | - | - | - | - |
| `set` | - | - | - | - |
| `set` | - | - | - | - |

### Call data

| From | To | Line | Call |
|---|---|---:|---|
| main | argparse.ArgumentParser | 414 | `argparse.ArgumentParser(description=...)` |
| main | __doc__.splitlines | 414 | `__doc__.splitlines(data not statically known)` |
| main | parser.add_argument | 415 | `parser.add_argument('--backend-port', type=int, default=8001, help='Port of the API; default %(default)s.')` |
| main | parser.add_argument | 416 | `parser.add_argument('--frontend-port', type=int, default=5173, help='Port of the frontend, also of your own one with --no-frontend; default %(default)s.')` |
| main | parser.add_argument | 418 | `parser.add_argument('--no-frontend', action='store_true', help='Run only the backend.')` |
| main | parser.add_argument | 419 | `parser.add_argument('--data-dir', type=Path, help='Use this new, empty directory and keep it; default is a temporary one removed on exit.')` |
| main | parser.parse_args | 420 | `parser.parse_args(data not statically known)` |
| main | reserved_ports | 423 | `reserved_ports(os.environ.get(...))` |
| reserved_ports | value.strip | 62 | `value.strip(data not statically known)` |
| reserved_ports | set | 63 | `set(data not statically known)` |
| reserved_ports | set | 64 | `set(data not statically known)` |

### Boundary effects

| Kind | Target | Step | Line |
|---|---|---|---:|
| environment_read | `os.environ.get` | `main` | 423 |
| mutation | `ports.add` | `reserved_ports` | 69 |

### Static analysis gaps

| Kind | Step | Target | Line |
|---|---|---|---:|
| external_call | `main` | `argparse.ArgumentParser` | 414 |
| external_call | `main` | `__doc__.splitlines` | 414 |
| unresolved_call | `main` | `parser.add_argument` | 415 |
| unresolved_call | `main` | `parser.add_argument` | 416 |
| unresolved_call | `main` | `parser.add_argument` | 418 |
| unresolved_call | `main` | `parser.add_argument` | 419 |
| unresolved_call | `main` | `parser.parse_args` | 420 |
| unresolved_call | `reserved_ports` | `value.strip` | 62 |
| step_limit | `main` | `first 12 steps` | 0 |

## Behavior

This flow starts at `main` and is classified as `process`. The generated call and data-flow sections are bounded static projections; runtime conditions and side effects require source-level confirmation.
