# role_lifecycle_example

**Entry point:** `main` (`process`)
**Source:** [role_lifecycle_example](../modules/role_lifecycle_example.md)
**Modules touched:** [role_lifecycle_example](../modules/role_lifecycle_example.md)

## Call sequence

> Static overview in presentation order, not runtime execution order. Arrows retain captured callers; representative internal continuations and boundary examples precede repeated helper detail.

<!-- Auto-generated from static call edges. Dashed arrows are external or unresolved calls. Reviewed runtime conditions and side effects belong in Behavior. -->
```mermaid
sequenceDiagram
    participant p0 as main
    participant p1 as read_advertisements
    participant p2 as plan
    participant p3 as load_contract
    participant p4 as _get
    participant p5 as argparse.ArgumentParser
    participant p6 as parser.add_argument
    participant p7 as __doc__.split
    participant p8 as parser.add_mutually_exclusive_group
    participant p9 as source.add_argument
    participant p10 as parser.parse_args
    participant p11 as os.environ.get
    participant p12 as parser.error
    participant p13 as json.loads (examples/integrations/rol…_lifecycle_example.py:main)
    participant p14 as args.capabilities.read_text
    participant p15 as json.loads(…).get
    participant p16 as args.server_features.read_text
    participant p17 as print
    participant p18 as json.dumps
    participant p19 as base_url.rstrip
    participant p20 as ValueError
    participant p21 as json.loads (examples/integrations/rol…e_example.py:load_contract)
    participant p22 as ', '.join
    participant p23 as path.read_text
    participant p24 as _get(…).get
    participant p25 as isinstance
    participant p26 as capabilities.get
    p0->>p1: read_advertisements
    p0->>p2: plan
    p0->>p3: load_contract
    p1->>p4: _get
    p0-->>p5: argparse.ArgumentParser(description=...)
    p0-->>p6: parser.add_argument('--role', choices=ROLES, required=True)
    p0-->>p7: __doc__.split('\n\n')
    p0-->>p8: parser.add_mutually_exclusive_group(required=True)
    p0-->>p9: source.add_argument('--base-url', help='WorkChord origin the role key comes from AGENT_API_KEY')
    p0-->>p9: source.add_argument('--capabilities', type=Path, help='Saved GET /api/agent/capabilities response')
    p0-->>p6: parser.add_argument('--server-features', type=Path, help='Saved GET /api/auth/me response (with --capabilities)')
    p0-->>p10: parser.parse_args(argv)
    p0-->>p11: os.environ.get('AGENT_API_KEY')
    p0-->>p12: parser.error("set AGENT_API_KEY to the role's own agent key")
    p0-->>p13: json.loads (examples/integrations/rol…_lifecycle_example.py:main)(args.capabilities.read_text(...))
    p0-->>p14: args.capabilities.read_text(encoding='utf-8')
    p0-->>p15: json.loads(…).get('features')
    p0-->>p13: json.loads (examples/integrations/rol…_lifecycle_example.py:main)(args.server_features.read_text(...))
    p0-->>p16: args.server_features.read_text(encoding='utf-8')
    p0-->>p17: print(json.dumps(...))
    p0-->>p18: json.dumps(result, indent=2)
    p1-->>p19: base_url.rstrip('/')
    p2-->>p20: ValueError(...)
    p3-->>p21: json.loads (examples/integrations/rol…e_example.py:load_contract)(path.read_text(...))
    p2-->>p22: ', '.join(ROLES)
    p3-->>p23: path.read_text(encoding='utf-8')
    p1-->>p24: _get(…).get('features')
    p2-->>p25: isinstance(capabilities, dict)
    p2-->>p25: isinstance(capabilities.get(...), list)
    p2-->>p26: capabilities.get('features')
```

> Call sequence diagram shows 30 of 57 interactions; 27 omitted to keep the visualization within the 30-interaction and generated-diagram limits, with uncertain identities omitted rather than inferred.

> Captured boundary calls: external 11 of 22 (11 omitted); unresolved 15 of 30 (15 omitted). These counts cover the captured static trace.

Omitted captured detail, grouped by actual caller occurrence and target module:

| Caller | Parent step | Target module | Kind | Omitted interactions |
| --- | --- | --- | --- | --- |
| `examples/integrations/role-lifecycle/role_lifecycle_example.py:_get` | 14 | - | external | 3 |
| `examples/integrations/role-lifecycle/role_lifecycle_example.py:_get` | 14 | - | unresolved | 1 |
| `examples/integrations/role-lifecycle/role_lifecycle_example.py:read_advertisements` | 12 | [examples/integrations/role-lifecycle/role_lifecycle_example.py](../modules/role_lifecycle_example.md) | internal | 1 |
| `examples/integrations/role-lifecycle/role_lifecycle_example.py:plan` | 26 | - | external | 8 |
| `examples/integrations/role-lifecycle/role_lifecycle_example.py:plan` | 26 | - | unresolved | 14 |
> Detailed flow queries retain their own coverage and limits; omitted paths may execute at runtime.

## Data flow

<!-- Auto-generated static analysis. Treat values and boundaries as best-effort hints, not runtime proof. -->

### Analysis coverage

**Effect analysis evaluated.** Flow assembly and source effect analysis are separate; empty observations do not prove an empty handler body.

Source steps: 6; effect analysis evaluated: 6, partial: 0, unavailable: 0. Counts include steps omitted from the displayed trace.

Collector observations for 6 source steps with known totals: observed: 41, emitted: 41, omitted: 0. Unavailable totals are excluded.

```mermaid
flowchart LR
    s1["1. main"]
    s2["2. argparse.ArgumentParser"]
    s3["3. __doc__.split"]
    s4["4. parser.add_argument"]
    s5["5. parser.add_mutually_exclusive_group"]
    s6["6. source.add_argument"]
    s7["7. source.add_argument"]
    s8["8. parser.add_argument"]
    s9["9. parser.parse_args"]
    s10["10. os.environ.get"]
    s11["11. parser.error"]
    s12["12. read_advertisements"]
    s1 -. "argparse.ArgumentParser(description=...)" .-> s2
    s1 -. "__doc__.split('\n\n')" .-> s3
    s1 -. "parser.add_argument('--role', choices=ROLES, required=True)" .-> s4
    s1 -. "parser.add_mutually_exclusive_group(required=True)" .-> s5
    s1 -. "source.add_argument('--base-url', help='WorkChord origin; the role key comes from AGENT_API_KEY')" .-> s6
    s1 -. "source.add_argument('--capabilities', type=Path, help='Saved GET /api/agent/capabilities response')" .-> s7
    s1 -. "parser.add_argument('--server-features', type=Path, help='Saved GET /api/auth/me response (with --capabilities)')" .-> s8
    s1 -. "parser.parse_args(argv)" .-> s9
    s1 -. "os.environ.get('AGENT_API_KEY')" .-> s10
    s1 -. "parser.error(#34;set AGENT_API_KEY to the role's own agent key#34;)" .-> s11
    s1 -->|"read_advertisements(args.base_url, key)"| s12
    b0["environment_read os.environ.get"]
    s1 -. "environment_read os.environ.get" .-> b0
    b1["filesystem_read args.capabilities.read_text"]
    s1 -. "filesystem_read args.capabilities.read_text" .-> b1
    b2["output print"]
    s1 -. "output print" .-> b2
    click s1 "../modules/role_lifecycle_example.md"
    click s12 "../modules/role_lifecycle_example.md"
    classDef boundary stroke:#b45309,stroke-dasharray: 4 2
    class b0 boundary
    class b1 boundary
    class b2 boundary
```

### Step data

| Step | Inputs | Reads | Writes | Returns |
|---|---|---|---|---|
| `main` | `argv: list[str] \| None` | `ROLES`, `Path`, `Path`, `EXIT_CODES` | - | `...` |
| `argparse.ArgumentParser` | - | - | - | - |
| `__doc__.split` | - | - | - | - |
| `parser.add_argument` | - | - | - | - |
| `parser.add_mutually_exclusive_group` | - | - | - | - |
| `source.add_argument` | - | - | - | - |
| `source.add_argument` | - | - | - | - |
| `parser.add_argument` | - | - | - | - |
| `parser.parse_args` | - | - | - | - |
| `os.environ.get` | - | - | - | - |
| `parser.error` | - | - | - | - |
| `read_advertisements` | `base_url: str`, `key: str` | `urllib`, `urllib` | - | `(...)` |

### Call data

| From | To | Line | Call |
|---|---|---:|---|
| main | argparse.ArgumentParser | 120 | `argparse.ArgumentParser(description=...)` |
| main | __doc__.split | 120 | `__doc__.split('\n\n')` |
| main | parser.add_argument | 121 | `parser.add_argument('--role', choices=ROLES, required=True)` |
| main | parser.add_mutually_exclusive_group | 122 | `parser.add_mutually_exclusive_group(required=True)` |
| main | source.add_argument | 123 | `source.add_argument('--base-url', help='WorkChord origin; the role key comes from AGENT_API_KEY')` |
| main | source.add_argument | 124 | `source.add_argument('--capabilities', type=Path, help='Saved GET /api/agent/capabilities response')` |
| main | parser.add_argument | 125 | `parser.add_argument('--server-features', type=Path, help='Saved GET /api/auth/me response (with --capabilities)')` |
| main | parser.parse_args | 126 | `parser.parse_args(argv)` |
| main | os.environ.get | 128 | `os.environ.get('AGENT_API_KEY')` |
| main | parser.error | 130 | `parser.error("set AGENT_API_KEY to the role's own agent key")` |
| main | read_advertisements | 131 | `read_advertisements(args.base_url, key)` |

### Boundary effects

| Kind | Target | Step | Line |
|---|---|---|---:|
| environment_read | `os.environ.get` | `main` | 128 |
| filesystem_read | `args.capabilities.read_text` | `main` | 133 |
| output | `print` | `main` | 140 |

### Static analysis gaps

| Kind | Step | Target | Line |
|---|---|---|---:|
| external_call | `main` | `argparse.ArgumentParser` | 120 |
| external_call | `main` | `__doc__.split` | 120 |
| unresolved_call | `main` | `parser.add_argument` | 121 |
| unresolved_call | `main` | `parser.add_mutually_exclusive_group` | 122 |
| unresolved_call | `main` | `source.add_argument` | 123 |
| unresolved_call | `main` | `source.add_argument` | 124 |
| unresolved_call | `main` | `parser.add_argument` | 125 |
| unresolved_call | `main` | `parser.parse_args` | 126 |
| unresolved_call | `main` | `parser.error` | 130 |
| step_limit | `main` | `first 12 steps` | 0 |

## Behavior

This flow starts at `main` and is classified as `process`. The generated call and data-flow sections are bounded static projections; runtime conditions and side effects require source-level confirmation.
