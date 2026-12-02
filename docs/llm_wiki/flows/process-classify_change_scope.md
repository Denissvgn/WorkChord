# classify_change_scope

**Entry point:** `main` (`process`)
**Source:** [classify_change_scope](../modules/classify_change_scope.md)
**Modules touched:** [ci_scope](../modules/ci_scope.md), [classify_change_scope](../modules/classify_change_scope.md)

**Related modules:** [ci_scope](../modules/ci_scope.md)

## Call sequence

> Static overview in presentation order, not runtime execution order. Arrows retain captured callers; representative internal continuations and boundary examples precede repeated helper detail.

<!-- Auto-generated from static call edges. Dashed arrows are external or unresolved calls. Reviewed runtime conditions and side effects belong in Behavior. -->
```mermaid
sequenceDiagram
    participant p0 as main
    participant p1 as classify
    participant p2 as os.environ.get
    participant p3 as print (scripts/ci/classify_change_scope.py:main)
    participant p4 as changed_paths (scripts/ci/classify_change_scope.py)
    participant p5 as docs_only (scripts/ci/classify_change_scope.py)
    participant p6 as predecessor_ok
    participant p7 as changed_paths (backend/app/ci_scope.py)
    participant p8 as docs_only (backend/app/ci_scope.py)
    participant p9 as Path.cwd
    participant p10 as print (scripts/ci/classify_change_scope.py:changed_paths)
    participant p11 as subprocess.run
    participant p12 as bool
    participant p13 as os.fsdecode
    participant p14 as all
    participant p15 as result.stdout.split
    participant p16 as documentation_path
    participant p17 as PurePosixPath
    participant p18 as len
    participant p19 as parts[…].lower().endswith
    participant p20 as parts[…].lower
    p0->>p1: classify
    p0-->>p2: os.environ.get('EVENT_NAME', '')
    p0-->>p2: os.environ.get('BASE_SHA', '')
    p0-->>p2: os.environ.get('HEAD_SHA', '')
    p0-->>p3: print (scripts/ci/classify_change_scope.py:main)(...)
    p1->>p4: changed_paths (scripts/ci/classify_change_scope.py)
    p1->>p5: docs_only (scripts/ci/classify_change_scope.py)
    p1-->>p6: predecessor_ok(base_sha)
    p4->>p7: changed_paths (backend/app/ci_scope.py)
    p5->>p8: docs_only (backend/app/ci_scope.py)
    p4-->>p9: Path.cwd
    p4-->>p10: print (scripts/ci/classify_change_scope.py:changed_paths)(..., file=sys.stderr)
    p7-->>p11: subprocess.run([...], cwd=root, capture_output=True, check=True, timeout=30)
    p8-->>p12: bool(paths)
    p7-->>p13: os.fsdecode(name)
    p8-->>p14: all(...)
    p7-->>p15: result.stdout.split(b'\x00')
    p8->>p16: documentation_path
    p16-->>p17: PurePosixPath(path)
    p16-->>p18: len(parts)
    p16-->>p18: len(parts)
    p16-->>p19: parts[…].lower().endswith('.md')
    p16-->>p20: parts[…].lower
```

> Call sequence diagram shows 23 of 23 interactions; 0 omitted to keep the visualization within the 30-interaction and generated-diagram limits, with uncertain identities omitted rather than inferred.

> Captured boundary calls: external 13 of 13 (0 omitted); unresolved 4 of 4 (0 omitted). These counts cover the captured static trace.
> Detailed flow queries retain their own coverage and limits; omitted paths may execute at runtime.

## Data flow

<!-- Auto-generated static analysis. Treat values and boundaries as best-effort hints, not runtime proof. -->

### Analysis coverage

**Effect analysis evaluated.** Flow assembly and source effect analysis are separate; empty observations do not prove an empty handler body.

Source steps: 7; effect analysis evaluated: 7, partial: 0, unavailable: 0. Counts include steps omitted from the displayed trace.

Collector observations for 7 source steps with known totals: observed: 35, emitted: 35, omitted: 0. Unavailable totals are excluded.

```mermaid
flowchart LR
    s1["1. main"]
    s2["2. classify"]
    s3["3. changed_paths (scripts/ci/classify_change_scope.py)"]
    s4["4. changed_paths (backend/app/ci_scope.py)"]
    s5["5. subprocess.run"]
    s6["6. os.fsdecode"]
    s7["7. result.stdout.split"]
    s8["8. Path.cwd"]
    s9["9. print (scripts/ci/classify_change_scope.py:changed_paths)"]
    s10["10. docs_only (scripts/ci/classify_change_scope.py)"]
    s11["11. docs_only (backend/app/ci_scope.py)"]
    s12["12. bool"]
    s1 -->|"classify(os.environ.get(...), os.environ.get(...), os.environ.get(...))"| s2
    s2 -->|"changed_paths (scripts/ci/classify_change_scope.py)(base_sha, head_sha)"| s3
    s3 -->|"changed_paths (backend/app/ci_scope.py)(base_sha, head_sha, Path.cwd(...))"| s4
    s4 -. "subprocess.run([...], cwd=root, capture_output=True, check=True, timeout=30)" .-> s5
    s4 -. "os.fsdecode(name)" .-> s6
    s4 -. "result.stdout.split(b'\x00')" .-> s7
    s3 -. "Path.cwd(data not statically known)" .-> s8
    s3 -. "print (scripts/ci/classify_change_scope.py:changed_paths)(..., file=sys.stderr)" .-> s9
    s2 -->|"docs_only (scripts/ci/classify_change_scope.py)(paths)"| s10
    s10 -->|"docs_only (backend/app/ci_scope.py)(paths, CHECKED_DOCUMENTS)"| s11
    s11 -. "bool(paths)" .-> s12
    b0["environment_read os.environ.get"]
    s1 -. "environment_read os.environ.get" .-> b0
    b1["environment_read os.environ.get"]
    s1 -. "environment_read os.environ.get" .-> b1
    b2["environment_read os.environ.get"]
    s1 -. "environment_read os.environ.get" .-> b2
    b3["output print"]
    s1 -. "output print" .-> b3
    b4["output print"]
    s3 -. "output print" .-> b4
    b5["process subprocess.run"]
    s4 -. "process subprocess.run" .-> b5
    click s1 "../modules/classify_change_scope.md"
    click s2 "../modules/classify_change_scope.md"
    click s3 "../modules/classify_change_scope.md"
    click s4 "../modules/ci_scope.md"
    click s10 "../modules/classify_change_scope.md"
    click s11 "../modules/ci_scope.md"
    classDef boundary stroke:#b45309,stroke-dasharray: 4 2
    class b0 boundary
    class b1 boundary
    class b2 boundary
    class b3 boundary
    class b4 boundary
    class b5 boundary
```

### Step data

| Step | Inputs | Reads | Writes | Returns |
|---|---|---|---|---|
| `main` | - | - | - | `0` |
| `classify` | `event_name: str`, `base_sha: str`, `head_sha: str`, `predecessor_ok: Callable[[str], bool]` | `CLASSIFIED_EVENTS` | - | `False`, `False`, `...` |
| `changed_paths (scripts/ci/classify_change_scope.py)` | `base_sha: str`, `head_sha: str` | `ZERO_SHA`, `subprocess`, `sys` | - | `None`, `diff_paths(...)`, `None` |
| `changed_paths (backend/app/ci_scope.py)` | `base: str`, `head: str`, `root: Path` | - | - | `...` |
| `subprocess.run` | - | - | - | - |
| `os.fsdecode` | - | - | - | - |
| `result.stdout.split` | - | - | - | - |
| `Path.cwd` | - | - | - | - |
| `print (scripts/ci/classify_change_scope.py:changed_paths)` | - | - | - | - |
| `docs_only (scripts/ci/classify_change_scope.py)` | `paths: list[str]` | `CHECKED_DOCUMENTS` | - | `classify_paths(...)` |
| `docs_only (backend/app/ci_scope.py)` | `paths: list[str]`, `checked: frozenset[str]` | - | - | `...` |
| `bool` | - | - | - | - |

### Call data

| From | To | Line | Call |
|---|---|---:|---|
| main | classify | 176 | `classify(os.environ.get(...), os.environ.get(...), os.environ.get(...))` |
| classify | changed_paths (scripts/ci/classify_change_scope.py) | 169 | `changed_paths(base_sha, head_sha)` |
| changed_paths (scripts/ci/classify_change_scope.py) | changed_paths (backend/app/ci_scope.py) | 76 | `diff_paths(base_sha, head_sha, Path.cwd(...))` |
| changed_paths (backend/app/ci_scope.py) | subprocess.run | 42 | `subprocess.run([...], cwd=root, capture_output=True, check=True, timeout=30)` |
| changed_paths (backend/app/ci_scope.py) | os.fsdecode | 44 | `os.fsdecode(name)` |
| changed_paths (backend/app/ci_scope.py) | result.stdout.split | 44 | `result.stdout.split(b'\x00')` |
| changed_paths (scripts/ci/classify_change_scope.py) | Path.cwd | 76 | `Path.cwd(data not statically known)` |
| changed_paths (scripts/ci/classify_change_scope.py) | print (scripts/ci/classify_change_scope.py:changed_paths) | 78 | `print(..., file=sys.stderr)` |
| classify | docs_only (scripts/ci/classify_change_scope.py) | 170 | `docs_only(paths)` |
| docs_only (scripts/ci/classify_change_scope.py) | docs_only (backend/app/ci_scope.py) | 68 | `classify_paths(paths, CHECKED_DOCUMENTS)` |
| docs_only (backend/app/ci_scope.py) | bool | 37 | `bool(paths)` |

### Boundary effects

| Kind | Target | Step | Line |
|---|---|---|---:|
| environment_read | `os.environ.get` | `main` | 177 |
| environment_read | `os.environ.get` | `main` | 178 |
| environment_read | `os.environ.get` | `main` | 179 |
| output | `print` | `main` | 181 |
| output | `print` | `changed_paths` | 78 |
| process | `subprocess.run` | `changed_paths` | 42 |

### Static analysis gaps

| Kind | Step | Target | Line |
|---|---|---|---:|
| external_call | `changed_paths` | `os.fsdecode` | 44 |
| unresolved_call | `changed_paths` | `result.stdout.split` | 44 |
| external_call | `changed_paths` | `Path.cwd` | 76 |
| step_limit | `main` | `first 12 steps` | 0 |

## Behavior

This flow starts at `main` and is classified as `process`. The generated call and data-flow sections are bounded static projections; runtime conditions and side effects require source-level confirmation.
