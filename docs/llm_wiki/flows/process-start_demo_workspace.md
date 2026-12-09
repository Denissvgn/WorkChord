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
    participant p2 as issue_local_admin_code
    participant p3 as admin_code_instructions
    participant p4 as demo_environment
    participant p5 as run_directory
    participant p6 as credentials_directory
    participant p7 as StopRequest
    participant p8 as run
    participant p9 as wait_ready
    participant p10 as monitor
    participant p11 as local_admin_code_shell_command
    participant p12 as local_admin_code_command
    participant p13 as backend_command
    participant p14 as find_uv
    participant p15 as argparse.ArgumentParser
    participant p16 as parser.add_argument
    participant p17 as __doc__.splitlines
    participant p18 as parser.parse_args
    participant p19 as args.data_dir.exists
    participant p20 as any (scripts/demo/start_demo_workspace.py:main)
    participant p21 as args.data_dir.iterdir
    participant p22 as SystemExit (scripts/demo/start_demo_workspace.py:main)
    participant p23 as args.data_dir.mkdir
    participant p24 as args.data_dir.resolve
    participant p25 as Path (scripts/demo/start_demo_workspace.py:main)
    participant p26 as tempfile.mkdtemp
    participant p27 as signal.signal
    p0->>p1: reexec_in_backend_environment
    p0->>p2: issue_local_admin_code
    p0->>p3: admin_code_instructions
    p0->>p4: demo_environment
    p0->>p5: run_directory
    p0->>p6: credentials_directory
    p0->>p7: StopRequest
    p0->>p8: run
    p0->>p9: wait_ready
    p0->>p10: monitor
    p3->>p11: local_admin_code_shell_command
    p2->>p12: local_admin_code_command
    p1->>p13: backend_command
    p1->>p14: find_uv
    p0-->>p15: argparse.ArgumentParser(description=...)
    p0-->>p16: parser.add_argument('--backend-port', type=int, default=8001)
    p0-->>p17: __doc__.splitlines
    p0-->>p16: parser.add_argument('--frontend-port', type=int, default=5173)
    p0-->>p16: parser.add_argument('--no-frontend', action='store_true', help='Run only the backend.')
    p0-->>p16: parser.add_argument('--data-dir', type=Path, help='Use this new, empty directory and keep it default is a temporary one removed on exit.')
    p0-->>p18: parser.parse_args
    p0-->>p19: args.data_dir.exists
    p0-->>p20: any (scripts/demo/start_demo_workspace.py:main)(args.data_dir.iterdir(...))
    p0-->>p21: args.data_dir.iterdir
    p0-->>p22: SystemExit (scripts/demo/start_demo_workspace.py:main)(...)
    p0-->>p23: args.data_dir.mkdir(parents=True, exist_ok=True)
    p0-->>p24: args.data_dir.resolve
    p0-->>p25: Path (scripts/demo/start_demo_workspace.py:main)(tempfile.mkdtemp(...))
    p0-->>p26: tempfile.mkdtemp(prefix='workchord-demo-')
    p0-->>p27: signal.signal(signal.SIGINT, request_stop)
```

> Call sequence diagram shows 30 of 109 interactions; 79 omitted to keep the visualization within the 30-interaction and generated-diagram limits, with uncertain identities omitted rather than inferred.

> Captured boundary calls: external 7 of 55 (48 omitted); unresolved 9 of 38 (29 omitted). These counts cover the captured static trace.

Omitted captured detail, grouped by actual caller occurrence and target module:

| Caller | Parent step | Target module | Kind | Omitted interactions |
| --- | --- | --- | --- | --- |
| `scripts/demo/start_demo_workspace.py:reexec_in_backend_environment` | 2 | - | external | 5 |
| `scripts/demo/start_demo_workspace.py:reexec_in_backend_environment` | 2 | - | unresolved | 3 |
| `scripts/demo/start_demo_workspace.py:backend_command` | 5 | - | external | 1 |
| `scripts/demo/start_demo_workspace.py:find_uv` | 10 | - | external | 4 |
| `scripts/demo/start_demo_workspace.py:find_uv` | 10 | - | unresolved | 1 |
| `scripts/demo/start_demo_workspace.py:demo_environment` | 34 | - | external | 6 |
| `scripts/demo/start_demo_workspace.py:demo_environment` | 34 | - | unresolved | 2 |
| `scripts/demo/start_demo_workspace.py:run_directory` | 43 | - | unresolved | 1 |
> Omission summary shows 8 of 22 groups; 14 further groups are not expanded here. Counts above include all omitted interactions.
> Detailed flow queries retain their own coverage and limits; omitted paths may execute at runtime.

## Data flow

<!-- Auto-generated static analysis. Treat values and boundaries as best-effort hints, not runtime proof. -->

### Analysis coverage

**Effect analysis partially available.** Flow assembly and source effect analysis are separate; empty observations do not prove an empty handler body.

Source steps: 17; effect analysis evaluated: 15, partial: 1, unavailable: 1. Counts include steps omitted from the displayed trace.

Collector observations for 16 source steps with known totals: observed: 106, emitted: 93, omitted: 13. Unavailable totals are excluded.

- Callable record unavailable for one or more source steps; those steps have no represented callable body.
- Effect collector omitted observations before flow assembly; displayed effects are partial.
- Effect collector totals unavailable; observed counts cover captured records only.

| Step | Callable record | Effect analysis | Collector totals | Observed | Emitted | Omitted |
|---|---|---|---|---:|---:|---:|
| `main` | `available` | `partial` | `available` | `31` | `18` | `13` |
| `reexec_in_backend_environment` | `available` | `evaluated` | `available` | `8` | `8` | `0` |
| `importlib.util.find_spec` | `not_applicable` | `not_applicable` | `not_applicable` | — | — | — |
| `environ.get` | `not_applicable` | `not_applicable` | `not_applicable` | — | — | — |
| `backend_command` | `available` | `evaluated` | `available` | `4` | `4` | `0` |
| `str (scripts/demo/start_demo_w…kspace.py:backend_command)` | `not_applicable` | `not_applicable` | `not_applicable` | — | — | — |
| `str (scripts/demo/start_demo_w…ec_in_backend_environment)` | `not_applicable` | `not_applicable` | `not_applicable` | — | — | — |
| `Path(…).resolve` | `not_applicable` | `not_applicable` | `not_applicable` | — | — | — |
| `Path (scripts/demo/start_demo_w…ec_in_backend_environment)` | `not_applicable` | `not_applicable` | `not_applicable` | — | — | — |
| `find_uv` | `available` | `evaluated` | `available` | `4` | `4` | `0` |
| `shutil.which` | `not_applicable` | `not_applicable` | `not_applicable` | — | — | — |
| `Path (scripts/demo/start_demo_workspace.py:find_uv)` | `not_applicable` | `not_applicable` | `not_applicable` | — | — | — |

```mermaid
flowchart LR
    s1["1. main"]
    s2["2. reexec_in_backend_environment"]
    s3["3. importlib.util.find_spec"]
    s4["4. environ.get"]
    s5["5. backend_command"]
    s6["6. str (scripts/demo/start_demo_w…kspace.py:backend_command)"]
    s7["7. str (scripts/demo/start_demo_w…ec_in_backend_environment)"]
    s8["8. Path(…).resolve"]
    s9["9. Path (scripts/demo/start_demo_w…ec_in_backend_environment)"]
    s10["10. find_uv"]
    s11["11. shutil.which"]
    s12["12. Path (scripts/demo/start_demo_workspace.py:find_uv)"]
    s1 -->|"reexec_in_backend_environment(...)"| s2
    s2 -. "importlib.util.find_spec('pydantic')" .-> s3
    s2 -. "environ.get(REEXEC_GUARD)" .-> s4
    s2 -->|"backend_command(str(...), arguments)"| s5
    s5 -. "str (scripts/demo/start_demo_w…kspace.py:backend_command)(BACKEND)" .-> s6
    s2 -. "str (scripts/demo/start_demo_w…ec_in_backend_environment)(...)" .-> s7
    s2 -. "Path(…).resolve(data not statically known)" .-> s8
    s2 -. "Path (scripts/demo/start_demo_w…ec_in_backend_environment)(__file__)" .-> s9
    s2 -->|"find_uv(data not statically known)"| s10
    s10 -. "shutil.which('uv')" .-> s11
    s10 -. "Path (scripts/demo/start_demo_workspace.py:find_uv)(sys.executable)" .-> s12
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
    click s2 "../modules/start_demo_workspace.md"
    click s5 "../modules/start_demo_workspace.md"
    click s10 "../modules/start_demo_workspace.md"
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
| `main` | - | `sys`, `Path`, `signal`, `signal`, `sys`, `ROOT`, `ROOT`, `subprocess` | - | `status`, `0` |
| `reexec_in_backend_environment` | `arguments: list[str]`, `environ: Optional[dict]`, `execv`, `dependencies_present: Optional[bool]` | `os`, `REEXEC_GUARD` | `environ[...]` | `none` |
| `importlib.util.find_spec` | - | - | - | - |
| `environ.get` | - | - | - | - |
| `backend_command` | `script: str`, `arguments: list[str]` | `BACKEND` | - | `[...]` |
| `str (scripts/demo/start_demo_w…kspace.py:backend_command)` | - | - | - | - |
| `str (scripts/demo/start_demo_w…ec_in_backend_environment)` | - | - | - | - |
| `Path(…).resolve` | - | - | - | - |
| `Path (scripts/demo/start_demo_w…ec_in_backend_environment)` | - | - | - | - |
| `find_uv` | - | `sys`, `os` | - | `found`, `...` |
| `shutil.which` | - | - | - | - |
| `Path (scripts/demo/start_demo_workspace.py:find_uv)` | - | - | - | - |

### Call data

| From | To | Line | Call |
|---|---|---:|---|
| main | reexec_in_backend_environment | 222 | `reexec_in_backend_environment(...)` |
| reexec_in_backend_environment | importlib.util.find_spec | 70 | `importlib.util.find_spec('pydantic')` |
| reexec_in_backend_environment | environ.get | 71 | `environ.get(REEXEC_GUARD)` |
| reexec_in_backend_environment | backend_command | 73 | `backend_command(str(...), arguments)` |
| backend_command | str (scripts/demo/start_demo_w…kspace.py:backend_command) | 58 | `str(BACKEND)` |
| reexec_in_backend_environment | str (scripts/demo/start_demo_w…ec_in_backend_environment) | 73 | `str(...)` |
| reexec_in_backend_environment | Path(…).resolve | 73 | `Path(__file__).resolve(data not statically known)` |
| reexec_in_backend_environment | Path (scripts/demo/start_demo_w…ec_in_backend_environment) | 73 | `Path(__file__)` |
| reexec_in_backend_environment | find_uv | 74 | `find_uv(data not statically known)` |
| find_uv | shutil.which | 49 | `shutil.which('uv')` |
| find_uv | Path (scripts/demo/start_demo_workspace.py:find_uv) | 52 | `Path(sys.executable)` |

### Boundary effects

| Kind | Target | Step | Line |
|---|---|---|---:|
| process | `subprocess.run` | `main` | 254 |
| process | `subprocess.Popen` | `main` | 264 |
| mutation | `children.append` | `main` | 268 |
| mutation | `children.append` | `main` | 275 |
| process | `subprocess.Popen` | `main` | 275 |
| output | `print` | `main` | 281 |
| output | `print` | `main` | 282 |
| output | `print` | `main` | 283 |

### Static analysis gaps

| Kind | Step | Target | Line |
|---|---|---|---:|
| external_call | `reexec_in_backend_environment` | `importlib.util.find_spec` | 70 |
| unresolved_call | `reexec_in_backend_environment` | `environ.get` | 71 |
| unresolved_call | `reexec_in_backend_environment` | `Path(__file__).resolve` | 73 |
| external_call | `find_uv` | `shutil.which` | 49 |
| step_limit | `main` | `first 12 steps` | 0 |

## Behavior

This flow starts at `main` and is classified as `process`. The generated call and data-flow sections are bounded static projections; runtime conditions and side effects require source-level confirmation.
