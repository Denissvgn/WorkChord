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
    participant p1 as demo_environment
    participant p2 as run_directory
    participant p3 as run
    participant p4 as wait_ready
    participant p5 as argparse.ArgumentParser
    participant p6 as parser.add_argument
    participant p7 as __doc__.splitlines
    participant p8 as parser.parse_args
    participant p9 as args.data_dir.exists
    participant p10 as any
    participant p11 as args.data_dir.iterdir
    participant p12 as SystemExit (scripts/demo/start_demo_workspace.py:main)
    participant p13 as args.data_dir.mkdir
    participant p14 as args.data_dir.resolve
    participant p15 as Path
    participant p16 as tempfile.mkdtemp
    participant p17 as subprocess.run (scripts/demo/start_demo_workspace.py:main)
    participant p18 as str (scripts/demo/start_demo_workspace.py:main)
    participant p19 as subprocess.Popen
    participant p20 as children.append
    participant p21 as (…).is_dir
    p0->>p1: demo_environment
    p0->>p2: run_directory
    p0->>p3: run
    p0->>p4: wait_ready
    p0-->>p5: argparse.ArgumentParser(description=...)
    p0-->>p6: parser.add_argument('--backend-port', type=int, default=8001)
    p0-->>p7: __doc__.splitlines
    p0-->>p6: parser.add_argument('--frontend-port', type=int, default=5173)
    p0-->>p6: parser.add_argument('--no-frontend', action='store_true', help='Run only the backend.')
    p0-->>p6: parser.add_argument('--data-dir', type=Path, help='Use this new, empty directory and keep it default is a temporary one removed on exit.')
    p0-->>p8: parser.parse_args
    p0-->>p9: args.data_dir.exists
    p0-->>p10: any(args.data_dir.iterdir(...))
    p0-->>p11: args.data_dir.iterdir
    p0-->>p12: SystemExit (scripts/demo/start_demo_workspace.py:main)(...)
    p0-->>p13: args.data_dir.mkdir(parents=True, exist_ok=True)
    p0-->>p14: args.data_dir.resolve
    p0-->>p15: Path(tempfile.mkdtemp(...))
    p0-->>p16: tempfile.mkdtemp(prefix='workchord-demo-')
    p0-->>p17: subprocess.run (scripts/demo/start_demo_workspace.py:main)([...], cwd=ROOT, env=environment, check=True, stdout=subprocess.DEVNULL)
    p0-->>p18: str (scripts/demo/start_demo_workspace.py:main)(...)
    p0-->>p18: str (scripts/demo/start_demo_workspace.py:main)(...)
    p0-->>p18: str (scripts/demo/start_demo_workspace.py:main)(skills_dir)
    p0-->>p19: subprocess.Popen([...], cwd=cwd, env=environment)
    p0-->>p18: str (scripts/demo/start_demo_workspace.py:main)(args.backend_port)
    p0-->>p20: children.append(backend)
    p0-->>p21: (…).is_dir
    p0-->>p12: SystemExit (scripts/demo/start_demo_workspace.py:main)('Run `npm ci --prefix frontend` first, or pass --no-frontend.')
    p0-->>p20: children.append(subprocess.Popen(...))
    p0-->>p19: subprocess.Popen([...], cwd=frontend, env=environment)
```

> Call sequence diagram shows 30 of 59 interactions; 29 omitted to keep the visualization within the 30-interaction and generated-diagram limits, with uncertain identities omitted rather than inferred.

> Captured boundary calls: external 14 of 33 (19 omitted); unresolved 12 of 21 (9 omitted). These counts cover the captured static trace.

Omitted captured detail, grouped by actual caller occurrence and target module:

| Caller | Parent step | Target module | Kind | Omitted interactions |
| --- | --- | --- | --- | --- |
| `scripts/demo/start_demo_workspace.py:demo_environment` | 17 | - | external | 5 |
| `scripts/demo/start_demo_workspace.py:demo_environment` | 17 | - | unresolved | 2 |
| `scripts/demo/start_demo_workspace.py:run_directory` | 25 | - | unresolved | 1 |
| `scripts/demo/start_demo_workspace.py:run` | 31 | - | external | 1 |
| `scripts/demo/start_demo_workspace.py:main` | 1 | [scripts/demo/start_demo_workspace.py](../modules/start_demo_workspace.md) | internal | 1 |
| `scripts/demo/start_demo_workspace.py:wait_ready` | 37 | - | external | 6 |
| `scripts/demo/start_demo_workspace.py:wait_ready` | 37 | - | unresolved | 1 |
| `scripts/demo/start_demo_workspace.py:main` | 1 | - | external | 7 |
> Omission summary shows 8 of 9 groups; 1 further groups are not expanded here. Counts above include all omitted interactions.
> Detailed flow queries retain their own coverage and limits; omitted paths may execute at runtime.

## Data flow

<!-- Auto-generated static analysis. Treat values and boundaries as best-effort hints, not runtime proof. -->

### Analysis coverage

**Effect analysis partially available.** Flow assembly and source effect analysis are separate; empty observations do not prove an empty handler body.

Source steps: 6; effect analysis evaluated: 5, partial: 1, unavailable: 0. Counts include steps omitted from the displayed trace.

Collector observations for 6 source steps with known totals: observed: 51, emitted: 45, omitted: 6. Unavailable totals are excluded.

- Effect collector omitted observations before flow assembly; displayed effects are partial.

| Step | Callable record | Effect analysis | Collector totals | Observed | Emitted | Omitted |
|---|---|---|---|---:|---:|---:|
| `main` | `available` | `partial` | `available` | `24` | `18` | `6` |
| `argparse.ArgumentParser` | `not_applicable` | `not_applicable` | `not_applicable` | — | — | — |
| `__doc__.splitlines` | `not_applicable` | `not_applicable` | `not_applicable` | — | — | — |
| `parser.add_argument` | `not_applicable` | `not_applicable` | `not_applicable` | — | — | — |
| `parser.add_argument` | `not_applicable` | `not_applicable` | `not_applicable` | — | — | — |
| `parser.add_argument` | `not_applicable` | `not_applicable` | `not_applicable` | — | — | — |
| `parser.add_argument` | `not_applicable` | `not_applicable` | `not_applicable` | — | — | — |
| `parser.parse_args` | `not_applicable` | `not_applicable` | `not_applicable` | — | — | — |
| `args.data_dir.exists` | `not_applicable` | `not_applicable` | `not_applicable` | — | — | — |
| `any` | `not_applicable` | `not_applicable` | `not_applicable` | — | — | — |
| `args.data_dir.iterdir` | `not_applicable` | `not_applicable` | `not_applicable` | — | — | — |
| `SystemExit (scripts/demo/start_demo_workspace.py:main)` | `not_applicable` | `not_applicable` | `not_applicable` | — | — | — |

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
    s9["9. args.data_dir.exists"]
    s10["10. any"]
    s11["11. args.data_dir.iterdir"]
    s12["12. SystemExit (scripts/demo/start_demo_workspace.py:main)"]
    s1 -. "argparse.ArgumentParser(description=...)" .-> s2
    s1 -. "__doc__.splitlines(data not statically known)" .-> s3
    s1 -. "parser.add_argument('--backend-port', type=int, default=8001)" .-> s4
    s1 -. "parser.add_argument('--frontend-port', type=int, default=5173)" .-> s5
    s1 -. "parser.add_argument('--no-frontend', action='store_true', help='Run only the backend.')" .-> s6
    s1 -. "parser.add_argument('--data-dir', type=Path, help='Use this new, empty directory and keep it; default is a temporary one removed on exit.')" .-> s7
    s1 -. "parser.parse_args(data not statically known)" .-> s8
    s1 -. "args.data_dir.exists(data not statically known)" .-> s9
    s1 -. "any(args.data_dir.iterdir(...))" .-> s10
    s1 -. "args.data_dir.iterdir(data not statically known)" .-> s11
    s1 -. "SystemExit (scripts/demo/start_demo_workspace.py:main)(...)" .-> s12
    b0["process subprocess.run"]
    s1 -. "process subprocess.run" .-> b0
    b1["process subprocess.Popen"]
    s1 -. "process subprocess.Popen" .-> b1
    b2["mutation children.append"]
    s1 -. "mutation children.append" .-> b2
    b3["mutation children.append"]
    s1 -. "mutation children.append" .-> b3
    b4["process subprocess.Popen"]
    s1 -. "process subprocess.Popen" .-> b4
    b5["output print"]
    s1 -. "output print" .-> b5
    b6["output print"]
    s1 -. "output print" .-> b6
    b7["output print"]
    s1 -. "output print" .-> b7
    click s1 "../modules/start_demo_workspace.md"
    classDef boundary stroke:#b45309,stroke-dasharray: 4 2
    class b0 boundary
    class b1 boundary
    class b2 boundary
    class b3 boundary
    class b4 boundary
    class b5 boundary
    class b6 boundary
    class b7 boundary
```

### Step data

| Step | Inputs | Reads | Writes | Returns |
|---|---|---|---|---|
| `main` | - | `Path`, `sys`, `ROOT`, `ROOT`, `subprocess`, `sys`, `subprocess`, `sys` | - | `1`, `0` |
| `argparse.ArgumentParser` | - | - | - | - |
| `__doc__.splitlines` | - | - | - | - |
| `parser.add_argument` | - | - | - | - |
| `parser.add_argument` | - | - | - | - |
| `parser.add_argument` | - | - | - | - |
| `parser.add_argument` | - | - | - | - |
| `parser.parse_args` | - | - | - | - |
| `args.data_dir.exists` | - | - | - | - |
| `any` | - | - | - | - |
| `args.data_dir.iterdir` | - | - | - | - |
| `SystemExit (scripts/demo/start_demo_workspace.py:main)` | - | - | - | - |

### Call data

| From | To | Line | Call |
|---|---|---:|---|
| main | argparse.ArgumentParser | 77 | `argparse.ArgumentParser(description=...)` |
| main | __doc__.splitlines | 77 | `__doc__.splitlines(data not statically known)` |
| main | parser.add_argument | 78 | `parser.add_argument('--backend-port', type=int, default=8001)` |
| main | parser.add_argument | 79 | `parser.add_argument('--frontend-port', type=int, default=5173)` |
| main | parser.add_argument | 80 | `parser.add_argument('--no-frontend', action='store_true', help='Run only the backend.')` |
| main | parser.add_argument | 81 | `parser.add_argument('--data-dir', type=Path, help='Use this new, empty directory and keep it; default is a temporary one removed on exit.')` |
| main | parser.parse_args | 82 | `parser.parse_args(data not statically known)` |
| main | args.data_dir.exists | 85 | `args.data_dir.exists(data not statically known)` |
| main | any | 85 | `any(args.data_dir.iterdir(...))` |
| main | args.data_dir.iterdir | 85 | `args.data_dir.iterdir(data not statically known)` |
| main | SystemExit (scripts/demo/start_demo_workspace.py:main) | 86 | `SystemExit(...)` |

### Boundary effects

| Kind | Target | Step | Line |
|---|---|---|---:|
| process | `subprocess.run` | `main` | 96 |
| process | `subprocess.Popen` | `main` | 106 |
| mutation | `children.append` | `main` | 110 |
| mutation | `children.append` | `main` | 117 |
| process | `subprocess.Popen` | `main` | 117 |
| output | `print` | `main` | 122 |
| output | `print` | `main` | 123 |
| output | `print` | `main` | 124 |

### Static analysis gaps

| Kind | Step | Target | Line |
|---|---|---|---:|
| external_call | `main` | `argparse.ArgumentParser` | 77 |
| external_call | `main` | `__doc__.splitlines` | 77 |
| unresolved_call | `main` | `parser.add_argument` | 78 |
| unresolved_call | `main` | `parser.add_argument` | 79 |
| unresolved_call | `main` | `parser.add_argument` | 80 |
| unresolved_call | `main` | `parser.add_argument` | 81 |
| unresolved_call | `main` | `parser.parse_args` | 82 |
| unresolved_call | `main` | `args.data_dir.exists` | 85 |
| external_call | `main` | `any` | 85 |
| unresolved_call | `main` | `args.data_dir.iterdir` | 85 |
| external_call | `main` | `SystemExit` | 86 |
| step_limit | `main` | `first 12 steps` | 0 |

## Behavior

This flow starts at `main` and is classified as `process`. The generated call and data-flow sections are bounded static projections; runtime conditions and side effects require source-level confirmation.
