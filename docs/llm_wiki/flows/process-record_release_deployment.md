# record_release_deployment

**Entry point:** `main` (`process`)
**Source:** [record_release_deployment](../modules/record_release_deployment.md)
**Modules touched:** [record_release_deployment](../modules/record_release_deployment.md)

## Call sequence

> Static overview in presentation order, not runtime execution order. Arrows retain captured callers; representative internal continuations and boundary examples precede repeated helper detail.

<!-- Auto-generated from static call edges. Dashed arrows are external or unresolved calls. Reviewed runtime conditions and side effects belong in Behavior. -->
```mermaid
sequenceDiagram
    participant p0 as main
    participant p1 as preflight
    participant p2 as build_payload
    participant p3 as post
    participant p4 as parser
    participant p5 as RecordRefused
    participant p6 as recovery_point
    participant p7 as deployed_time
    participant p8 as receipt_digest
    participant p9 as print
    participant p10 as argument_parser.parse_args
    participant p11 as argument_parser.error
    participant p12 as json.loads (scripts/server/record_release_deployment.py:main)
    participant p13 as args.receipt.read_text
    participant p14 as json.dumps (scripts/server/record_release_deployment.py:main)
    participant p15 as os.environ.get (scripts/server/record_release_deployment.py:main)
    participant p16 as type
    participant p17 as recorded.get
    participant p18 as argparse.ArgumentParser
    participant p19 as ENVIRONMENT_PATTERN.fullmatch (scripts/server/record_rel…se_deployment.py:preflight)
    participant p20 as isinstance
    participant p21 as api_url.rstrip
    participant p22 as argument_parser.add_argument
    participant p23 as receipt.get
    participant p24 as urllib.request.Request
    participant p25 as json.dumps(…).encode
    p0->>p1: preflight
    p0->>p2: build_payload
    p0->>p3: post
    p0->>p4: parser
    p0->>p5: RecordRefused
    p1->>p6: recovery_point
    p2->>p7: deployed_time
    p2->>p8: receipt_digest
    p0-->>p9: print(..., file=sys.stderr)
    p0-->>p10: argument_parser.parse_args(argv)
    p0-->>p11: argument_parser.error('--receipt and --deployed-at are required to record a deployment')
    p0-->>p12: json.loads (scripts/server/record_release_deployment.py:main)(args.receipt.read_text(...))
    p0-->>p13: args.receipt.read_text(encoding='utf-8')
    p0-->>p9: print(json.dumps(...))
    p0-->>p14: json.dumps (scripts/server/record_release_deployment.py:main)(payload, indent=2, sort_keys=True)
    p0-->>p15: os.environ.get (scripts/server/record_release_deployment.py:main)(API_KEY_ENV, '')
    p0-->>p9: print(..., file=sys.stderr)
    p0-->>p16: type(exc)
    p0-->>p9: print(..., file=sys.stderr)
    p0-->>p9: print(...)
    p0-->>p17: recorded.get('id')
    p4-->>p18: argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    p1-->>p19: ENVIRONMENT_PATTERN.fullmatch (scripts/server/record_rel…se_deployment.py:preflight)(...)
    p2-->>p20: isinstance(receipt, dict)
    p3-->>p21: api_url.rstrip('/')
    p4-->>p22: argument_parser.add_argument('--receipt', type=Path, help='The accepted receipt (read locally, never sent)')
    p2-->>p23: receipt.get('decision')
    p3-->>p24: urllib.request.Request(url, data=..., method='POST', headers={...})
    p4-->>p22: argument_parser.add_argument('--api-url', required=True, help='The WorkChord API base, for example http://127.0.0.1:8480/api')
    p3-->>p25: json.dumps(…).encode('utf-8')
```

> Call sequence diagram shows 30 of 89 interactions; 59 omitted to keep the visualization within the 30-interaction and generated-diagram limits, with uncertain identities omitted rather than inferred.

> Captured boundary calls: external 12 of 25 (13 omitted); unresolved 10 of 38 (28 omitted). These counts cover the captured static trace.

Omitted captured detail, grouped by actual caller occurrence and target module:

| Caller | Parent step | Target module | Kind | Omitted interactions |
| --- | --- | --- | --- | --- |
| `scripts/server/record_release_deployment.py:parser` | 2 | - | unresolved | 9 |
| `scripts/server/record_release_deployment.py:preflight` | 16 | [scripts/server/record_release_deployment.py](../modules/record_release_deployment.md) | internal | 5 |
| `scripts/server/record_release_deployment.py:recovery_point` | 19 | - | unresolved | 2 |
| `scripts/server/record_release_deployment.py:recovery_point` | 19 | - | external | 1 |
| `scripts/server/record_release_deployment.py:recovery_point` | 19 | [scripts/server/record_release_deployment.py](../modules/record_release_deployment.md) | internal | 1 |
| `scripts/server/record_release_deployment.py:preflight` | 16 | - | unresolved | 1 |
| `scripts/server/record_release_deployment.py:preflight` | 16 | - | external | 2 |
| `scripts/server/record_release_deployment.py:main` | 1 | [scripts/server/record_release_deployment.py](../modules/record_release_deployment.md) | internal | 1 |
> Omission summary shows 8 of 19 groups; 11 further groups are not expanded here. Counts above include all omitted interactions.
> Detailed flow queries retain their own coverage and limits; omitted paths may execute at runtime.

## Data flow

<!-- Auto-generated static analysis. Treat values and boundaries as best-effort hints, not runtime proof. -->

### Analysis coverage

**Effect analysis partially available.** Flow assembly and source effect analysis are separate; empty observations do not prove an empty handler body.

Source steps: 27; effect analysis evaluated: 10, partial: 0, unavailable: 17. Counts include steps omitted from the displayed trace.

Collector observations for 10 source steps with known totals: observed: 66, emitted: 66, omitted: 0. Unavailable totals are excluded.

- Callable record unavailable for one or more source steps; those steps have no represented callable body.
- Effect collector totals unavailable; observed counts cover captured records only.

| Step | Callable record | Effect analysis | Collector totals | Observed | Emitted | Omitted |
|---|---|---|---|---:|---:|---:|
| `main` | `available` | `evaluated` | `available` | `21` | `21` | `0` |
| `parser` | `available` | `evaluated` | `available` | `3` | `3` | `0` |
| `argparse.ArgumentParser` | `not_applicable` | `not_applicable` | `not_applicable` | — | — | — |
| `argument_parser.add_argument` | `not_applicable` | `not_applicable` | `not_applicable` | — | — | — |
| `argument_parser.add_argument` | `not_applicable` | `not_applicable` | `not_applicable` | — | — | — |
| `argument_parser.add_argument` | `not_applicable` | `not_applicable` | `not_applicable` | — | — | — |
| `argument_parser.add_argument` | `not_applicable` | `not_applicable` | `not_applicable` | — | — | — |
| `argument_parser.add_argument` | `not_applicable` | `not_applicable` | `not_applicable` | — | — | — |
| `argument_parser.add_argument` | `not_applicable` | `not_applicable` | `not_applicable` | — | — | — |
| `argument_parser.add_argument` | `not_applicable` | `not_applicable` | `not_applicable` | — | — | — |
| `argument_parser.add_argument` | `not_applicable` | `not_applicable` | `not_applicable` | — | — | — |
| `argument_parser.add_argument` | `not_applicable` | `not_applicable` | `not_applicable` | — | — | — |

```mermaid
flowchart LR
    s1["1. main"]
    s2["2. parser"]
    s3["3. argparse.ArgumentParser"]
    s4["4. argument_parser.add_argument"]
    s5["5. argument_parser.add_argument"]
    s6["6. argument_parser.add_argument"]
    s7["7. argument_parser.add_argument"]
    s8["8. argument_parser.add_argument"]
    s9["9. argument_parser.add_argument"]
    s10["10. argument_parser.add_argument"]
    s11["11. argument_parser.add_argument"]
    s12["12. argument_parser.add_argument"]
    s1 -->|"parser(data not statically known)"| s2
    s2 -. "argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)" .-> s3
    s2 -. "argument_parser.add_argument('--receipt', type=Path, help='The accepted receipt (read locally, never sent)')" .-> s4
    s2 -. "argument_parser.add_argument('--api-url', required=True, help='The WorkChord API base, for example http://127.0.0.1:8480/api')" .-> s5
    s2 -. "argument_parser.add_argument('--project-id', type=int, required=True)" .-> s6
    s2 -. "argument_parser.add_argument('--release-id', type=int, required=True)" .-> s7
    s2 -. "argument_parser.add_argument('--environment', required=True)" .-> s8
    s2 -. "argument_parser.add_argument('--deployed-at', help='ISO 8601 time the service came back')" .-> s9
    s2 -. "argument_parser.add_argument('--downtime-seconds', type=int)" .-> s10
    s2 -. "argument_parser.add_argument('--recovery-point-reference')" .-> s11
    s2 -. "argument_parser.add_argument('--expected-source-revision')" .-> s12
    b0["output print"]
    s1 -. "output print" .-> b0
    b1["filesystem_read args.receipt.read_text"]
    s1 -. "filesystem_read args.receipt.read_text" .-> b1
    b2["output print"]
    s1 -. "output print" .-> b2
    b3["environment_read os.environ.get"]
    s1 -. "environment_read os.environ.get" .-> b3
    b4["output print"]
    s1 -. "output print" .-> b4
    b5["output print"]
    s1 -. "output print" .-> b5
    b6["output print"]
    s1 -. "output print" .-> b6
    click s1 "../modules/record_release_deployment.md"
    click s2 "../modules/record_release_deployment.md"
    classDef boundary stroke:#b45309,stroke-dasharray: 4 2
    class b0 boundary
    class b1 boundary
    class b2 boundary
    class b3 boundary
    class b4 boundary
    class b5 boundary
    class b6 boundary
```

### Step data

| Step | Inputs | Reads | Writes | Returns |
|---|---|---|---|---|
| `main` | `argv` | `RecordRefused`, `sys`, `API_KEY_ENV`, `API_KEY_ENV`, `sys`, `RecordRefused`, `sys` | - | `3`, `0`, `0`, `2`, `3`, `0` |
| `parser` | - | `argparse`, `Path` | - | `argument_parser` |
| `argparse.ArgumentParser` | - | - | - | - |
| `argument_parser.add_argument` | - | - | - | - |
| `argument_parser.add_argument` | - | - | - | - |
| `argument_parser.add_argument` | - | - | - | - |
| `argument_parser.add_argument` | - | - | - | - |
| `argument_parser.add_argument` | - | - | - | - |
| `argument_parser.add_argument` | - | - | - | - |
| `argument_parser.add_argument` | - | - | - | - |
| `argument_parser.add_argument` | - | - | - | - |
| `argument_parser.add_argument` | - | - | - | - |

### Call data

| From | To | Line | Call |
|---|---|---:|---|
| main | parser | 164 | `parser(data not statically known)` |
| parser | argparse.ArgumentParser | 130 | `argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)` |
| parser | argument_parser.add_argument | 131 | `argument_parser.add_argument('--receipt', type=Path, help='The accepted receipt (read locally, never sent)')` |
| parser | argument_parser.add_argument | 132 | `argument_parser.add_argument('--api-url', required=True, help='The WorkChord API base, for example http://127.0.0.1:8480/api')` |
| parser | argument_parser.add_argument | 133 | `argument_parser.add_argument('--project-id', type=int, required=True)` |
| parser | argument_parser.add_argument | 134 | `argument_parser.add_argument('--release-id', type=int, required=True)` |
| parser | argument_parser.add_argument | 135 | `argument_parser.add_argument('--environment', required=True)` |
| parser | argument_parser.add_argument | 136 | `argument_parser.add_argument('--deployed-at', help='ISO 8601 time the service came back')` |
| parser | argument_parser.add_argument | 137 | `argument_parser.add_argument('--downtime-seconds', type=int)` |
| parser | argument_parser.add_argument | 138 | `argument_parser.add_argument('--recovery-point-reference')` |
| parser | argument_parser.add_argument | 139 | `argument_parser.add_argument('--expected-source-revision')` |

### Boundary effects

| Kind | Target | Step | Line |
|---|---|---|---:|
| output | `print` | `main` | 170 |
| filesystem_read | `args.receipt.read_text` | `main` | 177 |
| output | `print` | `main` | 187 |
| environment_read | `os.environ.get` | `main` | 189 |
| output | `print` | `main` | 194 |
| output | `print` | `main` | 197 |
| output | `print` | `main` | 200 |

### Static analysis gaps

| Kind | Step | Target | Line |
|---|---|---|---:|
| external_call | `parser` | `argparse.ArgumentParser` | 130 |
| unresolved_call | `parser` | `argument_parser.add_argument` | 131 |
| unresolved_call | `parser` | `argument_parser.add_argument` | 132 |
| unresolved_call | `parser` | `argument_parser.add_argument` | 133 |
| unresolved_call | `parser` | `argument_parser.add_argument` | 134 |
| unresolved_call | `parser` | `argument_parser.add_argument` | 135 |
| unresolved_call | `parser` | `argument_parser.add_argument` | 136 |
| unresolved_call | `parser` | `argument_parser.add_argument` | 137 |
| unresolved_call | `parser` | `argument_parser.add_argument` | 138 |
| unresolved_call | `parser` | `argument_parser.add_argument` | 139 |
| step_limit | `main` | `first 12 steps` | 0 |

## Behavior

This flow starts at `main` and is classified as `process`. The generated call and data-flow sections are bounded static projections; runtime conditions and side effects require source-level confirmation.
