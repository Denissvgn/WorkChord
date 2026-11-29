# iteration_hook_process

**Entry point:** `__main__` (`process`)
**Source:** [iteration_hook_process](../modules/iteration_hook_process.md)
**Modules touched:** [iteration_hook_process](../modules/iteration_hook_process.md)

## Call sequence

> Static overview in presentation order, not runtime execution order. Arrows retain captured callers; representative internal continuations and boundary examples precede repeated helper detail.

<!-- Auto-generated from static call edges. Dashed arrows are external or unresolved calls. Reviewed runtime conditions and side effects belong in Behavior. -->
```mermaid
sequenceDiagram
    participant p0 as __main__
    participant p1 as supervise
    participant p2 as json.loads
    participant p3 as sys.stdin.buffer.readline
    participant p4 as str
    participant p5 as Path
    participant p6 as target.with_suffix
    participant p7 as temporary.write_text
    participant p8 as json.dumps
    participant p9 as os.replace
    participant p10 as time.monotonic
    participant p11 as open
    participant p12 as subprocess.Popen
    participant p13 as select.select
    participant p14 as process.poll
    participant p15 as os.killpg
    participant p16 as process.wait
    participant p17 as spec.get
    participant p18 as remove_container
    participant p19 as subprocess.run
    participant p20 as RuntimeError
    p0->>p1: supervise
    p0-->>p2: json.loads(sys.stdin.buffer.readline(...))
    p0-->>p3: sys.stdin.buffer.readline
    p0-->>p4: str(exc)
    p0-->>p5: Path(sys.argv[...])
    p0-->>p6: target.with_suffix('.tmp')
    p0-->>p7: temporary.write_text(json.dumps(...))
    p0-->>p8: json.dumps(result)
    p0-->>p9: os.replace(temporary, target)
    p1-->>p10: time.monotonic
    p1-->>p11: open(spec[...], 'xb')
    p1-->>p12: subprocess.Popen(spec[...], cwd=spec[...], env=spec[...], stdin=subprocess.DEVNULL, stdout=log, stderr=subprocess.STDOUT, start_new_session=True)
    p1-->>p13: select.select([...], [...], [...], 0.05)
    p1-->>p14: process.poll
    p1-->>p10: time.monotonic
    p1-->>p15: os.killpg(process.pid, signal.SIGKILL)
    p1-->>p16: process.wait
    p1-->>p17: spec.get('container')
    p1->>p18: remove_container
    p18-->>p19: subprocess.run([...], env=env, stdin=subprocess.DEVNULL, capture_output=True, timeout=30)
    p18-->>p20: RuntimeError(...)
```

> Call sequence diagram shows 21 of 21 interactions; 0 omitted to keep the visualization within the 30-interaction and generated-diagram limits, with uncertain identities omitted rather than inferred.

> Captured boundary calls: external 14 of 14 (0 omitted); unresolved 5 of 5 (0 omitted). These counts cover the captured static trace.
> Detailed flow queries retain their own coverage and limits; omitted paths may execute at runtime.

## Data flow

<!-- Auto-generated static analysis. Treat values and boundaries as best-effort hints, not runtime proof. -->

### Analysis coverage

**Effect analysis partially available.** Flow assembly and source effect analysis are separate; empty observations do not prove an empty handler body.

Source steps: 3; effect analysis evaluated: 2, partial: 0, unavailable: 1. Counts include steps omitted from the displayed trace.

Collector observations for 2 source steps with known totals: observed: 11, emitted: 11, omitted: 0. Unavailable totals are excluded.

- Callable record unavailable for one or more source steps; those steps have no represented callable body.
- Effect collector totals unavailable; observed counts cover captured records only.

| Step | Callable record | Effect analysis | Collector totals | Observed | Emitted | Omitted |
|---|---|---|---|---:|---:|---:|
| `__main__` | `unavailable` | `unavailable` | `unavailable` | — | — | — |
| `supervise` | `available` | `evaluated` | `available` | `7` | `7` | `0` |
| `time.monotonic` | `not_applicable` | `not_applicable` | `not_applicable` | — | — | — |
| `open` | `not_applicable` | `not_applicable` | `not_applicable` | — | — | — |
| `subprocess.Popen` | `not_applicable` | `not_applicable` | `not_applicable` | — | — | — |
| `select.select` | `not_applicable` | `not_applicable` | `not_applicable` | — | — | — |
| `process.poll` | `not_applicable` | `not_applicable` | `not_applicable` | — | — | — |
| `time.monotonic` | `not_applicable` | `not_applicable` | `not_applicable` | — | — | — |
| `os.killpg` | `not_applicable` | `not_applicable` | `not_applicable` | — | — | — |
| `process.wait` | `not_applicable` | `not_applicable` | `not_applicable` | — | — | — |
| `spec.get` | `not_applicable` | `not_applicable` | `not_applicable` | — | — | — |
| `remove_container` | `available` | `evaluated` | `available` | `4` | `4` | `0` |

```mermaid
flowchart LR
    s1["1. __main__"]
    s2["2. supervise"]
    s3["3. time.monotonic"]
    s4["4. open"]
    s5["5. subprocess.Popen"]
    s6["6. select.select"]
    s7["7. process.poll"]
    s8["8. time.monotonic"]
    s9["9. os.killpg"]
    s10["10. process.wait"]
    s11["11. spec.get"]
    s12["12. remove_container"]
    s1 -->|"supervise(json.loads(...))"| s2
    s2 -. "time.monotonic(data not statically known)" .-> s3
    s2 -. "open(spec[...], 'xb')" .-> s4
    s2 -. "subprocess.Popen(spec[...], cwd=spec[...], env=spec[...], stdin=subprocess.DEVNULL, stdout=log, stderr=subprocess.STDOUT, start_new_session=True)" .-> s5
    s2 -. "select.select([...], [...], [...], 0.05)" .-> s6
    s2 -. "process.poll(data not statically known)" .-> s7
    s2 -. "time.monotonic(data not statically known)" .-> s8
    s2 -. "os.killpg(process.pid, signal.SIGKILL)" .-> s9
    s2 -. "process.wait(data not statically known)" .-> s10
    s2 -. "spec.get('container')" .-> s11
    s2 -->|"remove_container(spec[...], spec[...])"| s12
    b0["filesystem_write open"]
    s2 -. "filesystem_write open" .-> b0
    b1["process subprocess.Popen"]
    s2 -. "process subprocess.Popen" .-> b1
    b2["process subprocess.run"]
    s12 -. "process subprocess.run" .-> b2
    click s1 "../modules/iteration_hook_process.md"
    click s2 "../modules/iteration_hook_process.md"
    click s12 "../modules/iteration_hook_process.md"
    classDef boundary stroke:#b45309,stroke-dasharray: 4 2
    class b0 boundary
    class b1 boundary
    class b2 boundary
```

### Step data

| Step | Inputs | Reads | Writes | Returns |
|---|---|---|---|---|
| `__main__` | - | - | - | - |
| `supervise` | `spec` | `subprocess`, `sys`, `signal` | - | `{...}` |
| `time.monotonic` | - | - | - | - |
| `open` | - | - | - | - |
| `subprocess.Popen` | - | - | - | - |
| `select.select` | - | - | - | - |
| `process.poll` | - | - | - | - |
| `time.monotonic` | - | - | - | - |
| `os.killpg` | - | - | - | - |
| `process.wait` | - | - | - | - |
| `spec.get` | - | - | - | - |
| `remove_container` | `container`, `env` | `subprocess` | - | - |

### Call data

| From | To | Line | Call |
|---|---|---:|---|
| __main__ | supervise | 56 | `supervise(json.loads(...))` |
| supervise | time.monotonic | 25 | `time.monotonic(data not statically known)` |
| supervise | open | 26 | `open(spec[...], 'xb')` |
| supervise | subprocess.Popen | 27 | `subprocess.Popen(spec[...], cwd=spec[...], env=spec[...], stdin=subprocess.DEVNULL, stdout=log, stderr=subprocess.STDOUT, start_new_session=True)` |
| supervise | select.select | 32 | `select.select([...], [...], [...], 0.05)` |
| supervise | process.poll | 35 | `process.poll(data not statically known)` |
| supervise | time.monotonic | 39 | `time.monotonic(data not statically known)` |
| supervise | os.killpg | 44 | `os.killpg(process.pid, signal.SIGKILL)` |
| supervise | process.wait | 47 | `process.wait(data not statically known)` |
| supervise | spec.get | 48 | `spec.get('container')` |
| supervise | remove_container | 50 | `remove_container(spec[...], spec[...])` |

### Boundary effects

| Kind | Target | Step | Line |
|---|---|---|---:|
| filesystem_write | `open` | `supervise` | 26 |
| process | `subprocess.Popen` | `supervise` | 27 |
| process | `subprocess.run` | `remove_container` | 14 |

### Static analysis gaps

| Kind | Step | Target | Line |
|---|---|---|---:|
| external_call | `supervise` | `time.monotonic` | 25 |
| external_call | `supervise` | `select.select` | 32 |
| unresolved_call | `supervise` | `process.poll` | 35 |
| external_call | `supervise` | `time.monotonic` | 39 |
| external_call | `supervise` | `os.killpg` | 44 |
| unresolved_call | `supervise` | `process.wait` | 47 |
| unresolved_call | `supervise` | `spec.get` | 48 |
| step_limit | `__main__` | `first 12 steps` | 0 |

## Behavior

The supervisor captures the hook’s standard output and error in one log. It marks the attempt as interrupted if the scheduler closes its input pipe, or timed out if the deadline expires. Before returning the result, it kills any remaining processes in the hook’s process group, waits for the child, and requests removal of the named container for a Docker hook.
