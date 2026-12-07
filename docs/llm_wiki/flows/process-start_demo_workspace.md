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
    participant p1 as issue_local_admin_code
    participant p2 as admin_code_instructions
    participant p3 as demo_environment
    participant p4 as run_directory
    participant p5 as run
    participant p6 as wait_ready
    participant p7 as local_admin_code_shell_command
    participant p8 as local_admin_code_command
    participant p9 as argparse.ArgumentParser
    participant p10 as parser.add_argument
    participant p11 as __doc__.splitlines
    participant p12 as parser.parse_args
    participant p13 as args.data_dir.exists
    participant p14 as any
    participant p15 as args.data_dir.iterdir
    participant p16 as SystemExit (scripts/demo/start_demo_workspace.py:main)
    participant p17 as args.data_dir.mkdir
    participant p18 as args.data_dir.resolve
    participant p19 as Path
    participant p20 as tempfile.mkdtemp
    participant p21 as subprocess.run (scripts/demo/start_demo_workspace.py:main)
    participant p22 as str (scripts/demo/start_demo_workspace.py:main)
    participant p23 as subprocess.Popen
    participant p24 as children.append
    p0->>p1: issue_local_admin_code
    p0->>p2: admin_code_instructions
    p0->>p3: demo_environment
    p0->>p4: run_directory
    p0->>p5: run
    p0->>p6: wait_ready
    p2->>p7: local_admin_code_shell_command
    p1->>p8: local_admin_code_command
    p0-->>p9: argparse.ArgumentParser(description=...)
    p0-->>p10: parser.add_argument('--backend-port', type=int, default=8001)
    p0-->>p11: __doc__.splitlines
    p0-->>p10: parser.add_argument('--frontend-port', type=int, default=5173)
    p0-->>p10: parser.add_argument('--no-frontend', action='store_true', help='Run only the backend.')
    p0-->>p10: parser.add_argument('--data-dir', type=Path, help='Use this new, empty directory and keep it default is a temporary one removed on exit.')
    p0-->>p12: parser.parse_args
    p0-->>p13: args.data_dir.exists
    p0-->>p14: any(args.data_dir.iterdir(...))
    p0-->>p15: args.data_dir.iterdir
    p0-->>p16: SystemExit (scripts/demo/start_demo_workspace.py:main)(...)
    p0-->>p17: args.data_dir.mkdir(parents=True, exist_ok=True)
    p0-->>p18: args.data_dir.resolve
    p0-->>p19: Path(tempfile.mkdtemp(...))
    p0-->>p20: tempfile.mkdtemp(prefix='workchord-demo-')
    p0-->>p21: subprocess.run (scripts/demo/start_demo_workspace.py:main)([...], cwd=ROOT, env=environment, check=True, stdout=subprocess.DEVNULL)
    p0-->>p22: str (scripts/demo/start_demo_workspace.py:main)(...)
    p0-->>p22: str (scripts/demo/start_demo_workspace.py:main)(...)
    p0-->>p22: str (scripts/demo/start_demo_workspace.py:main)(skills_dir)
    p0-->>p23: subprocess.Popen([...], cwd=cwd, env=environment)
    p0-->>p22: str (scripts/demo/start_demo_workspace.py:main)(args.backend_port)
    p0-->>p24: children.append(backend)
```

> Call sequence diagram shows 30 of 81 interactions; 51 omitted to keep the visualization within the 30-interaction and generated-diagram limits, with uncertain identities omitted rather than inferred.

> Captured boundary calls: external 12 of 42 (30 omitted); unresolved 10 of 29 (19 omitted). These counts cover the captured static trace.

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
| `scripts/demo/start_demo_workspace.py:main` | 1 | - | unresolved | 7 |
> Omission summary shows 8 of 14 groups; 6 further groups are not expanded here. Counts above include all omitted interactions.
> Detailed flow queries retain their own coverage and limits; omitted paths may execute at runtime.

## Data flow

<!-- Auto-generated static analysis. Treat values and boundaries as best-effort hints, not runtime proof. -->

### Analysis coverage

**Effect analysis partially available.** Flow assembly and source effect analysis are separate; empty observations do not prove an empty handler body.

Source steps: 11; effect analysis evaluated: 10, partial: 1, unavailable: 0. Counts include steps omitted from the displayed trace.

Collector observations for 11 source steps with known totals: observed: 75, emitted: 67, omitted: 8. Unavailable totals are excluded.

- Effect collector omitted observations before flow assembly; displayed effects are partial.

| Step | Callable record | Effect analysis | Collector totals | Observed | Emitted | Omitted |
|---|---|---|---|---:|---:|---:|
| `main` | `available` | `partial` | `available` | `26` | `18` | `8` |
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
| main | argparse.ArgumentParser | 129 | `argparse.ArgumentParser(description=...)` |
| main | __doc__.splitlines | 129 | `__doc__.splitlines(data not statically known)` |
| main | parser.add_argument | 130 | `parser.add_argument('--backend-port', type=int, default=8001)` |
| main | parser.add_argument | 131 | `parser.add_argument('--frontend-port', type=int, default=5173)` |
| main | parser.add_argument | 132 | `parser.add_argument('--no-frontend', action='store_true', help='Run only the backend.')` |
| main | parser.add_argument | 133 | `parser.add_argument('--data-dir', type=Path, help='Use this new, empty directory and keep it; default is a temporary one removed on exit.')` |
| main | parser.parse_args | 134 | `parser.parse_args(data not statically known)` |
| main | args.data_dir.exists | 137 | `args.data_dir.exists(data not statically known)` |
| main | any | 137 | `any(args.data_dir.iterdir(...))` |
| main | args.data_dir.iterdir | 137 | `args.data_dir.iterdir(data not statically known)` |
| main | SystemExit (scripts/demo/start_demo_workspace.py:main) | 138 | `SystemExit(...)` |

### Boundary effects

| Kind | Target | Step | Line |
|---|---|---|---:|
| process | `subprocess.run` | `main` | 148 |
| process | `subprocess.Popen` | `main` | 158 |
| mutation | `children.append` | `main` | 162 |
| mutation | `children.append` | `main` | 169 |
| process | `subprocess.Popen` | `main` | 169 |
| output | `print` | `main` | 175 |
| output | `print` | `main` | 176 |
| output | `print` | `main` | 177 |

### Static analysis gaps

| Kind | Step | Target | Line |
|---|---|---|---:|
| external_call | `main` | `argparse.ArgumentParser` | 129 |
| external_call | `main` | `__doc__.splitlines` | 129 |
| unresolved_call | `main` | `parser.add_argument` | 130 |
| unresolved_call | `main` | `parser.add_argument` | 131 |
| unresolved_call | `main` | `parser.add_argument` | 132 |
| unresolved_call | `main` | `parser.add_argument` | 133 |
| unresolved_call | `main` | `parser.parse_args` | 134 |
| unresolved_call | `main` | `args.data_dir.exists` | 137 |
| external_call | `main` | `any` | 137 |
| unresolved_call | `main` | `args.data_dir.iterdir` | 137 |
| external_call | `main` | `SystemExit` | 138 |
| step_limit | `main` | `first 12 steps` | 0 |

## Behavior

`scripts/demo/start_demo_workspace.py` starts a disposable WorkChord for looking at every admin state. It builds the role skill release, creates a new SQLite database in a new temporary directory, migrates and seeds it with `app.cli.demo_workspace`, and runs the backend in demo mode with the published demo admin key, plus the frontend dev server when `frontend/node_modules` exists. It never reads database or admin-key values from `backend/.env`. Once the backend is ready it issues a local admin code against the demo database and prints it together with the command that issues a fresh one. Ctrl-C stops both processes and removes the data.
