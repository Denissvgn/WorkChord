# run_early_signal

**Entry point:** `main` (`process`)
**Source:** [run_early_signal](../modules/run_early_signal.md)
**Modules touched:** [run_early_signal](../modules/run_early_signal.md)

## Call sequence

> Static overview in presentation order, not runtime execution order. Arrows retain captured callers; representative internal continuations and boundary examples precede repeated helper detail.

<!-- Auto-generated from static call edges. Dashed arrows are external or unresolved calls. Reviewed runtime conditions and side effects belong in Behavior. -->
```mermaid
sequenceDiagram
    participant p0 as main
    participant p1 as run_session
    participant p2 as run
    participant p3 as Guard
    participant p4 as argparse.ArgumentParser
    participant p5 as parser.add_argument
    participant p6 as __doc__.splitlines
    participant p7 as parser.parse_args
    participant p8 as int
    participant p9 as Path
    participant p10 as pytest.main
    participant p11 as (…).is_file
    participant p12 as print
    participant p13 as json.loads
    participant p14 as runtime_environment
    participant p15 as validate_admin_url
    participant p16 as env.get
    participant p17 as tempfile.TemporaryDirectory
    participant p18 as env.update
    participant p19 as str
    participant p20 as min
    participant p21 as os.cpu_count
    participant p22 as Path(…).resolve
    participant p23 as json.dumps
    participant p24 as subprocess.run
    p0->>p1: run_session
    p0->>p2: run
    p1->>p3: Guard
    p0-->>p4: argparse.ArgumentParser(description=...)
    p0-->>p5: parser.add_argument('--collect-only', action='store_true', help='only check that the named tests exist')
    p0-->>p6: __doc__.splitlines
    p0-->>p7: parser.parse_args(argv)
    p1-->>p8: int(pytest.main(...))
    p2-->>p9: Path(root)
    p1-->>p10: pytest.main(args, plugins=[...])
    p2-->>p11: (…).is_file
    p2-->>p12: print('The early signal names missing files:', ..., sep='\n ', file=...)
    p1-->>p13: json.loads(expected)
    p2-->>p14: runtime_environment
    p2-->>p15: validate_admin_url(env.get(...))
    p2-->>p16: env.get('POSTGRES_ADMIN_URL', '')
    p2-->>p12: print(exc, file=...)
    p2-->>p17: tempfile.TemporaryDirectory(prefix='workchord-early-signal-')
    p2-->>p9: Path(temp)
    p2-->>p18: env.update(…)
    p2-->>p19: str(backend)
    p2-->>p19: str(...)
    p2-->>p20: min(SHARD_WORKERS[...], ...)
    p2-->>p21: os.cpu_count
    p2-->>p19: str(workers)
    p2-->>p19: str(...)
    p2-->>p22: Path(…).resolve
    p2-->>p9: Path(__file__)
    p2-->>p23: json.dumps(expected)
    p2-->>p24: subprocess.run(command, cwd=backend, env=env, timeout=timeout, stdout=output, stderr=...)
```

> Call sequence diagram shows 30 of 31 interactions; 1 omitted to keep the visualization within the 30-interaction and generated-diagram limits, with uncertain identities omitted rather than inferred.

> Captured boundary calls: external 21 of 22 (1 omitted); unresolved 6 of 6 (0 omitted). These counts cover the captured static trace.

Omitted captured detail, grouped by actual caller occurrence and target module:

| Caller | Parent step | Target module | Kind | Omitted interactions |
| --- | --- | --- | --- | --- |
| `scripts/ci/run_early_signal.py:run` | 11 | - | external | 1 |
> Detailed flow queries retain their own coverage and limits; omitted paths may execute at runtime.

## Data flow

<!-- Auto-generated static analysis. Treat values and boundaries as best-effort hints, not runtime proof. -->

### Analysis coverage

**Effect analysis evaluated.** Flow assembly and source effect analysis are separate; empty observations do not prove an empty handler body.

Source steps: 4; effect analysis evaluated: 4, partial: 0, unavailable: 0. Counts include steps omitted from the displayed trace.

Collector observations for 4 source steps with known totals: observed: 39, emitted: 39, omitted: 0. Unavailable totals are excluded.

```mermaid
flowchart LR
    s1["1. main"]
    s2["2. run_session"]
    s3["3. int"]
    s4["4. pytest.main"]
    s5["5. Guard"]
    s6["6. json.loads"]
    s7["7. argparse.ArgumentParser"]
    s8["8. __doc__.splitlines"]
    s9["9. parser.add_argument"]
    s10["10. parser.parse_args"]
    s11["11. run"]
    s12["12. Path"]
    s1 -->|"run_session(argv[...], ...)"| s2
    s2 -. "int(pytest.main(...))" .-> s3
    s2 -. "pytest.main(args, plugins=[...])" .-> s4
    s2 -->|"Guard(...)"| s5
    s2 -. "json.loads(expected)" .-> s6
    s1 -. "argparse.ArgumentParser(description=...)" .-> s7
    s1 -. "__doc__.splitlines(data not statically known)" .-> s8
    s1 -. "parser.add_argument('--collect-only', action='store_true', help='only check that the named tests exist')" .-> s9
    s1 -. "parser.parse_args(argv)" .-> s10
    s1 -->|"run(ROOT, EARLY_SIGNAL, minimum=MINIMUM_CASES, collect_only=args.collect_only)"| s11
    s11 -. "Path(root)" .-> s12
    b0["output print"]
    s11 -. "output print" .-> b0
    b1["output print"]
    s11 -. "output print" .-> b1
    b2["mutation env.update"]
    s11 -. "mutation env.update" .-> b2
    b3["process subprocess.run"]
    s11 -. "process subprocess.run" .-> b3
    b4["output print"]
    s11 -. "output print" .-> b4
    click s1 "../modules/run_early_signal.md"
    click s2 "../modules/run_early_signal.md"
    click s5 "../modules/run_early_signal.md"
    click s11 "../modules/run_early_signal.md"
    classDef boundary stroke:#b45309,stroke-dasharray: 4 2
    class b0 boundary
    class b1 boundary
    class b2 boundary
    class b3 boundary
    class b4 boundary
```

### Step data

| Step | Inputs | Reads | Writes | Returns |
|---|---|---|---|---|
| `main` | `argv` | `sys`, `ROOT`, `EARLY_SIGNAL`, `MINIMUM_CASES` | - | `run_session(...)`, `run(...)` |
| `run_session` | `expected`, `args` | - | - | `int(...)` |
| `int` | - | - | - | - |
| `pytest.main` | - | - | - | - |
| `Guard` | `required`, `minimum` | - | `self.required`, `self.minimum`, `self.collected`, `self.skipped`, `self.ran` | - |
| `json.loads` | - | - | - | - |
| `argparse.ArgumentParser` | - | - | - | - |
| `__doc__.splitlines` | - | - | - | - |
| `parser.add_argument` | - | - | - | - |
| `parser.parse_args` | - | - | - | - |
| `run` | `root`, `required`, `minimum`, `collect_only`, `timeout`, `output` | `sys`, `sys`, `SHARD_WORKERS`, `sys`, `subprocess`, `subprocess`, `sys` | - | `1`, `2`, `...`, `1` |
| `Path` | - | - | - | - |

### Call data

| From | To | Line | Call |
|---|---|---:|---|
| main | run_session | 191 | `run_session(argv[...], ...)` |
| run_session | int | 147 | `int(pytest.main(...))` |
| run_session | pytest.main | 147 | `pytest.main(args, plugins=[...])` |
| run_session | Guard | 147 | `Guard(...)` |
| run_session | json.loads | 147 | `json.loads(expected)` |
| main | argparse.ArgumentParser | 192 | `argparse.ArgumentParser(description=...)` |
| main | __doc__.splitlines | 192 | `__doc__.splitlines(data not statically known)` |
| main | parser.add_argument | 193 | `parser.add_argument('--collect-only', action='store_true', help='only check that the named tests exist')` |
| main | parser.parse_args | 194 | `parser.parse_args(argv)` |
| main | run | 195 | `run(ROOT, EARLY_SIGNAL, minimum=MINIMUM_CASES, collect_only=args.collect_only)` |
| run | Path | 155 | `Path(root)` |

### Boundary effects

| Kind | Target | Step | Line |
|---|---|---|---:|
| output | `print` | `run` | 158 |
| output | `print` | `run` | 165 |
| mutation | `env.update` | `run` | 169 |
| process | `subprocess.run` | `run` | 181 |
| output | `print` | `run` | 184 |

### Static analysis gaps

| Kind | Step | Target | Line |
|---|---|---|---:|
| external_call | `run_session` | `pytest.main` | 147 |
| external_call | `run_session` | `json.loads` | 147 |
| external_call | `main` | `argparse.ArgumentParser` | 192 |
| external_call | `main` | `__doc__.splitlines` | 192 |
| unresolved_call | `main` | `parser.add_argument` | 193 |
| unresolved_call | `main` | `parser.parse_args` | 194 |
| step_limit | `main` | `first 12 steps` | 0 |

## Behavior

This flow starts at `main` and is classified as `process`. The generated call and data-flow sections are bounded static projections; runtime conditions and side effects require source-level confirmation.
