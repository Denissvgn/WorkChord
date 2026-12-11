# generate_client_contract

**Entry point:** `main` (`process`)
**Source:** [generate_client_contract](../modules/generate_client_contract.md)
**Modules touched:** [generate_client_contract](../modules/generate_client_contract.md)

**Related modules:** [app_main](../modules/app_main.md)

## Call sequence

> Static overview in presentation order, not runtime execution order. Arrows retain captured callers; representative internal continuations and boundary examples precede repeated helper detail.

<!-- Auto-generated from static call edges. Dashed arrows are external or unresolved calls. Reviewed runtime conditions and side effects belong in Behavior. -->
```mermaid
sequenceDiagram
    participant p0 as main
    participant p1 as argparse.ArgumentParser
    participant p2 as parser.add_argument
    participant p3 as sorted (scripts/generate_client_contract.py:main)
    participant p4 as parser.parse_args
    participant p5 as serialized_contract
    participant p6 as output.exists
    participant p7 as output.read_text
    participant p8 as parser.exit
    participant p9 as output.parent.mkdir
    participant p10 as output.write_text
    participant p11 as json.dumps
    participant p12 as build_contract
    participant p13 as app.openapi
    participant p14 as set
    participant p15 as schema[…].keys
    participant p16 as ValueError
    participant p17 as sorted (scripts/generate_client_contract.py:build_contract)
    participant p18 as collect
    participant p19 as capabilities
    p0-->>p1: argparse.ArgumentParser(description=__doc__)
    p0-->>p2: parser.add_argument('--contract', choices=sorted(...), default='client')
    p0-->>p3: sorted (scripts/generate_client_contract.py:main)(CONTRACTS)
    p0-->>p2: parser.add_argument('--output', type=Path)
    p0-->>p2: parser.add_argument('--check', action='store_true')
    p0-->>p4: parser.parse_args
    p0->>p5: serialized_contract
    p0-->>p6: output.exists
    p0-->>p7: output.read_text
    p0-->>p8: parser.exit(1, ...)
    p0-->>p9: output.parent.mkdir(parents=True, exist_ok=True)
    p0-->>p10: output.write_text(expected)
    p5-->>p11: json.dumps(build_contract(...), ensure_ascii=False, indent=2, sort_keys=True)
    p5->>p12: build_contract
    p12-->>p13: app.openapi
    p12-->>p14: set(route_paths)
    p12-->>p15: schema[…].keys
    p12-->>p16: ValueError(...)
    p12-->>p17: sorted (scripts/generate_client_contract.py:build_contract)(missing)
    p12-->>p18: collect(paths)
    p12-->>p19: capabilities(paths, components)
```

> Call sequence diagram shows 21 of 21 interactions; 0 omitted to keep the visualization within the 30-interaction and generated-diagram limits, with uncertain identities omitted rather than inferred.

> Captured boundary calls: external 6 of 6 (0 omitted); unresolved 13 of 13 (0 omitted). These counts cover the captured static trace.
> Detailed flow queries retain their own coverage and limits; omitted paths may execute at runtime.

## Data flow

<!-- Auto-generated static analysis. Treat values and boundaries as best-effort hints, not runtime proof. -->

### Analysis coverage

**Effect analysis evaluated.** Flow assembly and source effect analysis are separate; empty observations do not prove an empty handler body.

Source steps: 3; effect analysis evaluated: 3, partial: 0, unavailable: 0. Counts include steps omitted from the displayed trace.

Collector observations for 3 source steps with known totals: observed: 14, emitted: 14, omitted: 0. Unavailable totals are excluded.

```mermaid
flowchart LR
    s1["1. main"]
    s2["2. argparse.ArgumentParser"]
    s3["3. parser.add_argument"]
    s4["4. sorted (scripts/generate_client_contract.py:main)"]
    s5["5. parser.add_argument"]
    s6["6. parser.add_argument"]
    s7["7. parser.parse_args"]
    s8["8. serialized_contract"]
    s9["9. json.dumps"]
    s10["10. build_contract"]
    s11["11. app.openapi"]
    s12["12. set"]
    s1 -. "argparse.ArgumentParser(description=__doc__)" .-> s2
    s1 -. "parser.add_argument('--contract', choices=sorted(...), default='client')" .-> s3
    s1 -. "sorted (scripts/generate_client_contract.py:main)(CONTRACTS)" .-> s4
    s1 -. "parser.add_argument('--output', type=Path)" .-> s5
    s1 -. "parser.add_argument('--check', action='store_true')" .-> s6
    s1 -. "parser.parse_args(data not statically known)" .-> s7
    s1 -->|"serialized_contract(args.contract)"| s8
    s8 -. "json.dumps(build_contract(...), ensure_ascii=False, indent=2, sort_keys=True)" .-> s9
    s8 -->|"build_contract(name)"| s10
    s10 -. "app.openapi(data not statically known)" .-> s11
    s10 -. "set(route_paths)" .-> s12
    b0["filesystem_read output.read_text"]
    s1 -. "filesystem_read output.read_text" .-> b0
    b1["filesystem_write output.write_text"]
    s1 -. "filesystem_write output.write_text" .-> b1
    click s1 "../modules/generate_client_contract.md"
    click s8 "../modules/generate_client_contract.md"
    click s10 "../modules/generate_client_contract.md"
    classDef boundary stroke:#b45309,stroke-dasharray: 4 2
    class b0 boundary
    class b1 boundary
```

### Step data

| Step | Inputs | Reads | Writes | Returns |
|---|---|---|---|---|
| `main` | - | `CONTRACTS`, `Path`, `CONTRACTS`, `CONTRACTS` | - | - |
| `argparse.ArgumentParser` | - | - | - | - |
| `parser.add_argument` | - | - | - | - |
| `sorted (scripts/generate_client_contract.py:main)` | - | - | - | - |
| `parser.add_argument` | - | - | - | - |
| `parser.add_argument` | - | - | - | - |
| `parser.parse_args` | - | - | - | - |
| `serialized_contract` | `name` | - | - | `...` |
| `json.dumps` | - | - | - | - |
| `build_contract` | `name` | `CONTRACTS`, `app` | `contract[...]`, `contract[...]` | `contract` |
| `app.openapi` | - | - | - | - |
| `set` | - | - | - | - |

### Call data

| From | To | Line | Call |
|---|---|---:|---|
| main | argparse.ArgumentParser | 154 | `argparse.ArgumentParser(description=__doc__)` |
| main | parser.add_argument | 155 | `parser.add_argument('--contract', choices=sorted(...), default='client')` |
| main | sorted (scripts/generate_client_contract.py:main) | 155 | `sorted(CONTRACTS)` |
| main | parser.add_argument | 156 | `parser.add_argument('--output', type=Path)` |
| main | parser.add_argument | 157 | `parser.add_argument('--check', action='store_true')` |
| main | parser.parse_args | 158 | `parser.parse_args(data not statically known)` |
| main | serialized_contract | 160 | `serialized_contract(args.contract)` |
| serialized_contract | json.dumps | 150 | `json.dumps(build_contract(...), ensure_ascii=False, indent=2, sort_keys=True)` |
| serialized_contract | build_contract | 150 | `build_contract(name)` |
| build_contract | app.openapi | 113 | `app.openapi(data not statically known)` |
| build_contract | set | 114 | `set(route_paths)` |

### Boundary effects

| Kind | Target | Step | Line |
|---|---|---|---:|
| filesystem_read | `output.read_text` | `main` | 162 |
| filesystem_write | `output.write_text` | `main` | 167 |

### Static analysis gaps

| Kind | Step | Target | Line |
|---|---|---|---:|
| external_call | `main` | `argparse.ArgumentParser` | 154 |
| unresolved_call | `main` | `parser.add_argument` | 155 |
| external_call | `main` | `sorted` | 155 |
| unresolved_call | `main` | `parser.add_argument` | 156 |
| unresolved_call | `main` | `parser.add_argument` | 157 |
| unresolved_call | `main` | `parser.parse_args` | 158 |
| external_call | `serialized_contract` | `json.dumps` | 150 |
| unresolved_call | `build_contract` | `app.openapi` | 113 |
| step_limit | `main` | `first 12 steps` | 0 |

## Behavior

The exporter reads registered schema metadata without starting the HTTP lifespan. It follows referenced component schemas, serializes deterministically, and either writes the requested artifact or compares exact bytes under --check. Route removal fails explicitly. It provides a shared contract baseline without introducing a public feature-capability endpoint.
