# delivery_target

**Entry point:** `main` (`process`)
**Source:** [delivery_target](../modules/delivery_target.md)
**Modules touched:** [delivery_target](../modules/delivery_target.md)

## Call sequence

> Static overview in presentation order, not runtime execution order. Arrows retain captured callers; representative internal continuations and boundary examples precede repeated helper detail.

<!-- Auto-generated from static call edges. Dashed arrows are external or unresolved calls. Reviewed runtime conditions and side effects belong in Behavior. -->
```mermaid
sequenceDiagram
    participant p0 as main
    participant p1 as read
    participant p2 as fence_refused
    participant p3 as write
    participant p4 as Path
    participant p5 as (…).exists
    participant p6 as json.loads (backend/tests/support/delivery_target.py:main)
    participant p7 as (…).read_text (backend/tests/support/delivery_target.py:main)
    participant p8 as faults.get
    participant p9 as time.sleep
    participant p10 as subprocess.Popen
    participant p11 as evidence.write_text
    participant p12 as json.dumps (backend/tests/support/delivery_target.py:main)
    participant p13 as state.items
    participant p14 as (…).open
    participant p15 as log.write
    participant p16 as copy.write_text
    participant p17 as hashlib.sha256(…).hexdigest
    participant p18 as hashlib.sha256
    participant p19 as copy.read_bytes
    p0->>p1: read
    p0->>p2: fence_refused
    p0->>p3: write
    p0-->>p4: Path(os.environ[...])
    p0-->>p5: (…).exists
    p0-->>p6: json.loads (backend/tests/support/delivery_target.py:main)(...)
    p0-->>p7: (…).read_text (backend/tests/support/delivery_target.py:main)
    p0-->>p8: faults.get(kind)
    p0-->>p9: time.sleep(60)
    p0-->>p10: subprocess.Popen([...], close_fds=...)
    p0-->>p9: time.sleep(60)
    p0-->>p4: Path(env[...])
    p0-->>p11: evidence.write_text('not json')
    p0-->>p11: evidence.write_text(json.dumps(...))
    p0-->>p12: json.dumps (backend/tests/support/delivery_target.py:main)({...})
    p0-->>p11: evidence.write_text(json.dumps(...))
    p0-->>p12: json.dumps (backend/tests/support/delivery_target.py:main)(...)
    p0-->>p13: state.items
    p0-->>p11: evidence.write_text(json.dumps(...))
    p0-->>p12: json.dumps (backend/tests/support/delivery_target.py:main)(state)
    p0-->>p14: (…).open('a')
    p0-->>p15: log.write(...)
    p0-->>p16: copy.write_text(json.dumps(...))
    p0-->>p12: json.dumps (backend/tests/support/delivery_target.py:main)(...)
    p0-->>p17: hashlib.sha256(…).hexdigest
    p0-->>p18: hashlib.sha256(copy.read_bytes(...))
    p0-->>p19: copy.read_bytes
    p0-->>p16: copy.write_text('damaged')
    p0-->>p17: hashlib.sha256(…).hexdigest
    p0-->>p18: hashlib.sha256(copy.read_bytes(...))
```

> Call sequence diagram shows 30 of 63 interactions; 33 omitted to keep the visualization within the 30-interaction and generated-diagram limits, with uncertain identities omitted rather than inferred.

> Captured boundary calls: external 12 of 22 (10 omitted); unresolved 15 of 34 (19 omitted). These counts cover the captured static trace.

Omitted captured detail, grouped by actual caller occurrence and target module:

| Caller | Parent step | Target module | Kind | Omitted interactions |
| --- | --- | --- | --- | --- |
| `backend/tests/support/delivery_target.py:read` | 10 | - | external | 1 |
| `backend/tests/support/delivery_target.py:read` | 10 | - | unresolved | 1 |
| `backend/tests/support/delivery_target.py:fence_refused` | 24 | - | unresolved | 3 |
| `backend/tests/support/delivery_target.py:fence_refused` | 24 | - | external | 2 |
| `backend/tests/support/delivery_target.py:main` | 1 | - | unresolved | 13 |
| `backend/tests/support/delivery_target.py:main` | 1 | - | external | 6 |
| `backend/tests/support/delivery_target.py:write` | 43 | - | unresolved | 2 |
| `backend/tests/support/delivery_target.py:write` | 43 | - | external | 1 |
> Omission summary shows 8 of 9 groups; 1 further groups are not expanded here. Counts above include all omitted interactions.
> Detailed flow queries retain their own coverage and limits; omitted paths may execute at runtime.

## Data flow

<!-- Auto-generated static analysis. Treat values and boundaries as best-effort hints, not runtime proof. -->

### Analysis coverage

**Effect analysis partially available.** Flow assembly and source effect analysis are separate; empty observations do not prove an empty handler body.

Source steps: 8; effect analysis evaluated: 7, partial: 1, unavailable: 0. Counts include steps omitted from the displayed trace.

Collector observations for 8 source steps with known totals: observed: 57, emitted: 46, omitted: 11. Unavailable totals are excluded.

- Effect collector omitted observations before flow assembly; displayed effects are partial.

| Step | Callable record | Effect analysis | Collector totals | Observed | Emitted | Omitted |
|---|---|---|---|---:|---:|---:|
| `main` | `available` | `partial` | `available` | `37` | `26` | `11` |
| `Path` | `not_applicable` | `not_applicable` | `not_applicable` | — | — | — |
| `(…).exists` | `not_applicable` | `not_applicable` | `not_applicable` | — | — | — |
| `json.loads (backend/tests/support/delivery_target.py:main)` | `not_applicable` | `not_applicable` | `not_applicable` | — | — | — |
| `(…).read_text (backend/tests/support/delivery_target.py:main)` | `not_applicable` | `not_applicable` | `not_applicable` | — | — | — |
| `faults.get` | `not_applicable` | `not_applicable` | `not_applicable` | — | — | — |
| `time.sleep` | `not_applicable` | `not_applicable` | `not_applicable` | — | — | — |
| `subprocess.Popen` | `not_applicable` | `not_applicable` | `not_applicable` | — | — | — |
| `time.sleep` | `not_applicable` | `not_applicable` | `not_applicable` | — | — | — |
| `read` | `available` | `evaluated` | `available` | `2` | `2` | `0` |
| `json.loads (backend/tests/support/delivery_target.py:read)` | `not_applicable` | `not_applicable` | `not_applicable` | — | — | — |
| `(…).read_text (backend/tests/support/delivery_target.py:read)` | `not_applicable` | `not_applicable` | `not_applicable` | — | — | — |

```mermaid
flowchart LR
    s1["1. main"]
    s2["2. Path"]
    s3["3. (…).exists"]
    s4["4. json.loads (backend/tests/support/delivery_target.py:main)"]
    s5["5. (…).read_text (backend/tests/support/delivery_target.py:main)"]
    s6["6. faults.get"]
    s7["7. time.sleep"]
    s8["8. subprocess.Popen"]
    s9["9. time.sleep"]
    s10["10. read"]
    s11["11. json.loads (backend/tests/support/delivery_target.py:read)"]
    s12["12. (…).read_text (backend/tests/support/delivery_target.py:read)"]
    s1 -. "Path(os.environ[...])" .-> s2
    s1 -. "(…).exists(data not statically known)" .-> s3
    s1 -. "json.loads (backend/tests/support/delivery_target.py:main)(...)" .-> s4
    s1 -. "(…).read_text (backend/tests/support/delivery_target.py:main)(data not statically known)" .-> s5
    s1 -. "faults.get(kind)" .-> s6
    s1 -. "time.sleep(60)" .-> s7
    s1 -. "subprocess.Popen([...], close_fds=...)" .-> s8
    s1 -. "time.sleep(60)" .-> s9
    s1 -->|"read(root)"| s10
    s10 -. "json.loads (backend/tests/support/delivery_target.py:read)(...)" .-> s11
    s10 -. "(…).read_text (backend/tests/support/delivery_target.py:read)(data not statically known)" .-> s12
    b0["environment_read os.environ[...]"]
    s1 -. "environment_read os.environ[...]" .-> b0
    b1["process subprocess.Popen"]
    s1 -. "process subprocess.Popen" .-> b1
    b2["filesystem_write evidence.write_text"]
    s1 -. "filesystem_write evidence.write_text" .-> b2
    b3["filesystem_write evidence.write_text"]
    s1 -. "filesystem_write evidence.write_text" .-> b3
    b4["filesystem_write evidence.write_text"]
    s1 -. "filesystem_write evidence.write_text" .-> b4
    b5["filesystem_write evidence.write_text"]
    s1 -. "filesystem_write evidence.write_text" .-> b5
    b6["filesystem_write copy.write_text"]
    s1 -. "filesystem_write copy.write_text" .-> b6
    b7["filesystem_write copy.write_text"]
    s1 -. "filesystem_write copy.write_text" .-> b7
    click s1 "../modules/delivery_target.md"
    click s10 "../modules/delivery_target.md"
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
| `main` | `kind` | `os`, `sys` | `state[...]`, `state[...]`, `result[...]`, `state[...]`, `state[...]`, `result[...]`, `result[...]` | `1`, `0`, `...`, `3`, `4`, `...`, `...`, `...` |
| `Path` | - | - | - | - |
| `(…).exists` | - | - | - | - |
| `json.loads (backend/tests/support/delivery_target.py:main)` | - | - | - | - |
| `(…).read_text (backend/tests/support/delivery_target.py:main)` | - | - | - | - |
| `faults.get` | - | - | - | - |
| `time.sleep` | - | - | - | - |
| `subprocess.Popen` | - | - | - | - |
| `time.sleep` | - | - | - | - |
| `read` | `root` | - | - | `json.loads(...)` |
| `json.loads (backend/tests/support/delivery_target.py:read)` | - | - | - | - |
| `(…).read_text (backend/tests/support/delivery_target.py:read)` | - | - | - | - |

### Call data

| From | To | Line | Call |
|---|---|---:|---|
| main | Path | 35 | `Path(os.environ[...])` |
| main | (…).exists | 36 | `(root / 'faults.json').exists(data not statically known)` |
| main | json.loads (backend/tests/support/delivery_target.py:main) | 36 | `json.loads(...)` |
| main | (…).read_text (backend/tests/support/delivery_target.py:main) | 36 | `(root / 'faults.json').read_text(data not statically known)` |
| main | faults.get | 37 | `faults.get(kind)` |
| main | time.sleep | 41 | `time.sleep(60)` |
| main | subprocess.Popen | 46 | `subprocess.Popen([...], close_fds=...)` |
| main | time.sleep | 47 | `time.sleep(60)` |
| main | read | 48 | `read(root)` |
| read | json.loads (backend/tests/support/delivery_target.py:read) | 17 | `json.loads(...)` |
| read | (…).read_text (backend/tests/support/delivery_target.py:read) | 17 | `(root / 'state.json').read_text(data not statically known)` |

### Boundary effects

| Kind | Target | Step | Line |
|---|---|---|---:|
| environment_read | `os.environ[...]` | `main` | 35 |
| process | `subprocess.Popen` | `main` | 46 |
| filesystem_write | `evidence.write_text` | `main` | 53 |
| filesystem_write | `evidence.write_text` | `main` | 55 |
| filesystem_write | `evidence.write_text` | `main` | 57 |
| filesystem_write | `evidence.write_text` | `main` | 59 |
| filesystem_write | `copy.write_text` | `main` | 70 |
| filesystem_write | `copy.write_text` | `main` | 73 |

### Static analysis gaps

| Kind | Step | Target | Line |
|---|---|---|---:|
| unresolved_call | `main` | `(root / 'faults.json').exists` | 36 |
| external_call | `main` | `json.loads` | 36 |
| unresolved_call | `main` | `(root / 'faults.json').read_text` | 36 |
| unresolved_call | `main` | `faults.get` | 37 |
| external_call | `main` | `time.sleep` | 41 |
| external_call | `main` | `time.sleep` | 47 |
| external_call | `read` | `json.loads` | 17 |
| unresolved_call | `read` | `(root / 'state.json').read_text` | 17 |
| step_limit | `main` | `first 12 steps` | 0 |

## Behavior

This flow starts at `main` and is classified as `process`. The generated call and data-flow sections are bounded static projections; runtime conditions and side effects require source-level confirmation.
