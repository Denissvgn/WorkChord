# iteration_cli_child

**Entry point:** `__main__` (`process`)
**Source:** [iteration_cli_child](../modules/iteration_cli_child.md)
**Modules touched:** [iteration_cli_child](../modules/iteration_cli_child.md)

**Related modules:** [iteration_ci](../modules/iteration_ci.md)

## Call sequence

> Static overview in presentation order, not runtime execution order. Arrows retain captured callers; representative internal continuations and boundary examples precede repeated helper detail.

<!-- Auto-generated from static call edges. Dashed arrows are external or unresolved calls. Reviewed runtime conditions and side effects belong in Behavior. -->
```mermaid
sequenceDiagram
    participant p0 as __main__
    participant p1 as run
    participant p2 as json.loads
    participant p3 as sys.argv.pop
    participant p4 as github
    participant p5 as Provider
    participant p6 as datetime.fromisoformat
    participant p7 as timedelta
    participant p8 as runpy.run_path
    participant p9 as str
    participant p10 as Path(…).with_name
    participant p11 as Path
    p0->>p1: run
    p0-->>p2: json.loads(sys.argv.pop(...))
    p0-->>p3: sys.argv.pop(1)
    p1-->>p4: github(command_runner=github_command, **=kwargs)
    p1-->>p5: Provider
    p1-->>p6: datetime.fromisoformat(now)
    p1-->>p7: timedelta(seconds=elapsed)
    p1-->>p8: runpy.run_path(str(...), run_name='__main__')
    p1-->>p9: str(...)
    p1-->>p10: Path(…).with_name('workchord-iteration')
    p1-->>p11: Path(sys.executable)
```

> Call sequence diagram shows 11 of 11 interactions; 0 omitted to keep the visualization within the 30-interaction and generated-diagram limits, with uncertain identities omitted rather than inferred.

> Captured boundary calls: external 7 of 7 (0 omitted); unresolved 3 of 3 (0 omitted). These counts cover the captured static trace.
> Detailed flow queries retain their own coverage and limits; omitted paths may execute at runtime.

## Data flow

<!-- Auto-generated static analysis. Treat values and boundaries as best-effort hints, not runtime proof. -->

### Analysis coverage

**Effect analysis partially available.** Flow assembly and source effect analysis are separate; empty observations do not prove an empty handler body.

Source steps: 2; effect analysis evaluated: 1, partial: 0, unavailable: 1. Counts include steps omitted from the displayed trace.

Collector observations for 1 source steps with known totals: observed: 13, emitted: 13, omitted: 0. Unavailable totals are excluded.

- Callable record unavailable for one or more source steps; those steps have no represented callable body.
- Effect collector totals unavailable; observed counts cover captured records only.

| Step | Callable record | Effect analysis | Collector totals | Observed | Emitted | Omitted |
|---|---|---|---|---:|---:|---:|
| `__main__` | `unavailable` | `unavailable` | `unavailable` | — | — | — |
| `run` | `available` | `evaluated` | `available` | `13` | `13` | `0` |
| `github` | `not_applicable` | `not_applicable` | `not_applicable` | — | — | — |
| `Provider` | `not_applicable` | `not_applicable` | `not_applicable` | — | — | — |
| `datetime.fromisoformat` | `not_applicable` | `not_applicable` | `not_applicable` | — | — | — |
| `timedelta` | `not_applicable` | `not_applicable` | `not_applicable` | — | — | — |
| `runpy.run_path` | `not_applicable` | `not_applicable` | `not_applicable` | — | — | — |
| `str` | `not_applicable` | `not_applicable` | `not_applicable` | — | — | — |
| `Path(…).with_name` | `not_applicable` | `not_applicable` | `not_applicable` | — | — | — |
| `Path` | `not_applicable` | `not_applicable` | `not_applicable` | — | — | — |
| `json.loads` | `not_applicable` | `not_applicable` | `not_applicable` | — | — | — |
| `sys.argv.pop` | `not_applicable` | `not_applicable` | `not_applicable` | — | — | — |

```mermaid
flowchart LR
    s1["1. __main__"]
    s2["2. run"]
    s3["3. github"]
    s4["4. Provider"]
    s5["5. datetime.fromisoformat"]
    s6["6. timedelta"]
    s7["7. runpy.run_path"]
    s8["8. str"]
    s9["9. Path(…).with_name"]
    s10["10. Path"]
    s11["11. json.loads"]
    s12["12. sys.argv.pop"]
    s1 -->|"run(**=json.loads(...))"| s2
    s2 -. "github(command_runner=github_command, **=kwargs)" .-> s3
    s2 -. "Provider(data not statically known)" .-> s4
    s2 -. "datetime.fromisoformat(now)" .-> s5
    s2 -. "timedelta(seconds=elapsed)" .-> s6
    s2 -. "runpy.run_path(str(...), run_name='__main__')" .-> s7
    s2 -. "str(...)" .-> s8
    s2 -. "Path(…).with_name('workchord-iteration')" .-> s9
    s2 -. "Path(sys.executable)" .-> s10
    s1 -. "json.loads(sys.argv.pop(...))" .-> s11
    s1 -. "sys.argv.pop(1)" .-> s12
    click s1 "../modules/iteration_cli_child.md"
    click s2 "../modules/iteration_cli_child.md"
```

### Step data

| Step | Inputs | Reads | Writes | Returns |
|---|---|---|---|---|
| `__main__` | - | - | - | - |
| `run` | `now`, `github_adapter`, `read_delays`, `intent_delay` | `iteration_publish`, `iteration_publish`, `httpx` | `iteration_publish._write_atomic`, `iteration_publish.GitHubCli`, `iteration_publish.GitHubCli`, `iteration_supervisor._now`, `iteration_supervisor._monotonic`, `httpx.Client` | - |
| `github` | - | - | - | - |
| `Provider` | - | - | - | - |
| `datetime.fromisoformat` | - | - | - | - |
| `timedelta` | - | - | - | - |
| `runpy.run_path` | - | - | - | - |
| `str` | - | - | - | - |
| `Path(…).with_name` | - | - | - | - |
| `Path` | - | - | - | - |
| `json.loads` | - | - | - | - |
| `sys.argv.pop` | - | - | - | - |

### Call data

| From | To | Line | Call |
|---|---|---:|---|
| __main__ | run | 97 | `run(**=json.loads(...))` |
| run | github | 87 | `github(command_runner=github_command, **=kwargs)` |
| run | Provider | 89 | `Provider(data not statically known)` |
| run | datetime.fromisoformat | 90 | `datetime.fromisoformat(now)` |
| run | timedelta | 90 | `timedelta(seconds=elapsed)` |
| run | runpy.run_path | 93 | `runpy.run_path(str(...), run_name='__main__')` |
| run | str | 93 | `str(...)` |
| run | Path(…).with_name | 93 | `Path(sys.executable).with_name('workchord-iteration')` |
| run | Path | 93 | `Path(sys.executable)` |
| __main__ | json.loads | 97 | `json.loads(sys.argv.pop(...))` |
| __main__ | sys.argv.pop | 97 | `sys.argv.pop(1)` |

### Boundary effects

*No boundary-effect observations were captured in this static trace.*

### Static analysis gaps

| Kind | Step | Target | Line |
|---|---|---|---:|
| unresolved_call | `run` | `github` | 87 |
| unresolved_call | `run` | `Provider` | 89 |
| external_call | `run` | `datetime.fromisoformat` | 90 |
| external_call | `run` | `timedelta` | 90 |
| external_call | `run` | `runpy.run_path` | 93 |
| unresolved_call | `run` | `Path(sys.executable).with_name` | 93 |
| external_call | `__main__` | `json.loads` | 97 |
| external_call | `__main__` | `sys.argv.pop` | 97 |

## Behavior

The child reads its invocation settings from the first argument, forwards the remaining arguments to the installed iteration CLI, and exchanges provider and WorkChord requests with its parent over standard input and output. Each invocation has its own interpreter and process lifetime.
