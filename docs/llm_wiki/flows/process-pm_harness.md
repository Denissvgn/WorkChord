# pm_harness

**Entry point:** `main` (`process`)
**Source:** [pm_harness](../modules/pm_harness.md)
**Modules touched:** [pm_harness](../modules/pm_harness.md)

## Call sequence

> Static overview in presentation order, not runtime execution order. Arrows retain captured callers; representative internal continuations and boundary examples precede repeated helper detail.

<!-- Auto-generated from static call edges. Dashed arrows are external or unresolved calls. Reviewed runtime conditions and side effects belong in Behavior. -->
```mermaid
sequenceDiagram
    participant p0 as main
    participant p1 as enroll
    participant p2 as activate
    participant p3 as private_read
    participant p4 as request
    participant p5 as installation_path
    participant p6 as private_write
    participant p7 as NoRedirect
    participant p8 as argparse.ArgumentParser
    participant p9 as parser.add_subparsers
    participant p10 as commands.add_parser
    participant p11 as register.add_argument
    participant p12 as takeover.add_argument
    participant p13 as subcommand.add_argument
    participant p14 as parser.parse_args
    participant p15 as json.loads (scripts/api_keys/pm_harness.py:main)
    participant p16 as print (scripts/api_keys/pm_harness.py:main)
    participant p17 as json.dumps (scripts/api_keys/pm_harness.py:main)
    participant p18 as parser.exit
    participant p19 as args.session_file.resolve
    participant p20 as pm_key.startswith
    participant p21 as args.connection_file.resolve (scripts/api_keys/pm_harness.py:activate)
    participant p22 as json.loads (scripts/api_keys/pm_harness.py:enroll)
    p0->>p1: enroll
    p0->>p2: activate
    p0->>p3: private_read
    p0->>p4: request
    p1->>p5: installation_path
    p2->>p6: private_write
    p4->>p7: NoRedirect
    p0-->>p8: argparse.ArgumentParser(description=__doc__)
    p0-->>p9: parser.add_subparsers(dest='command', required=True)
    p0-->>p10: commands.add_parser('enroll', help='Enroll using the PM key and the private grant file')
    p0-->>p11: register.add_argument('--server', required=True)
    p0-->>p11: register.add_argument('--pm-key-file', required=True, type=Path)
    p0-->>p11: register.add_argument('--grant-file', required=True, type=Path)
    p0-->>p11: register.add_argument('--handoff-digest', required=True)
    p0-->>p10: commands.add_parser('status', help='Read the current writing session and its generation')
    p0-->>p10: commands.add_parser('activate', help='Take control at the generation shown by status')
    p0-->>p12: takeover.add_argument('--expected-generation', required=True, type=int)
    p0-->>p12: takeover.add_argument('--session-file', required=True, type=Path)
    p0-->>p13: subcommand.add_argument('--connection-file', required=True, type=Path)
    p0-->>p14: parser.parse_args
    p0-->>p15: json.loads (scripts/api_keys/pm_harness.py:main)(private_read(...))
    p0-->>p16: print (scripts/api_keys/pm_harness.py:main)(json.dumps(...))
    p0-->>p17: json.dumps (scripts/api_keys/pm_harness.py:main)(request(...), indent=2)
    p0-->>p18: parser.exit(1, 'The connection file or server response is not valid JSON.\n')
    p0-->>p18: parser.exit(1, 'Could not read or write the required private file, or the server returned an incomplete response.\n')
    p0-->>p18: parser.exit(1, ...)
    p2-->>p19: args.session_file.resolve
    p1-->>p20: pm_key.startswith('{')
    p2-->>p21: args.connection_file.resolve (scripts/api_keys/pm_harness.py:activate)
    p1-->>p22: json.loads (scripts/api_keys/pm_harness.py:enroll)(pm_key)
```

> Call sequence diagram shows 30 of 93 interactions; 63 omitted to keep the visualization within the 30-interaction and generated-diagram limits, with uncertain identities omitted rather than inferred.

> Captured boundary calls: external 5 of 42 (37 omitted); unresolved 18 of 36 (18 omitted). These counts cover the captured static trace.

Omitted captured detail, grouped by actual caller occurrence and target module:

| Caller | Parent step | Target module | Kind | Omitted interactions |
| --- | --- | --- | --- | --- |
| `scripts/api_keys/pm_harness.py:enroll` | 15 | [scripts/api_keys/pm_harness.py](../modules/pm_harness.md) | internal | 5 |
| `scripts/api_keys/pm_harness.py:private_read` | 16 | - | unresolved | 4 |
| `scripts/api_keys/pm_harness.py:private_read` | 16 | - | external | 5 |
| `scripts/api_keys/pm_harness.py:enroll` | 15 | - | external | 7 |
| `scripts/api_keys/pm_harness.py:installation_path` | 30 | - | external | 3 |
| `scripts/api_keys/pm_harness.py:enroll` | 15 | - | unresolved | 4 |
| `scripts/api_keys/pm_harness.py:private_write` | 43 | - | external | 4 |
| `scripts/api_keys/pm_harness.py:private_write` | 43 | - | unresolved | 4 |
> Omission summary shows 8 of 13 groups; 5 further groups are not expanded here. Counts above include all omitted interactions.
> Detailed flow queries retain their own coverage and limits; omitted paths may execute at runtime.

## Data flow

<!-- Auto-generated static analysis. Treat values and boundaries as best-effort hints, not runtime proof. -->

### Analysis coverage

**Effect analysis partially available.** Flow assembly and source effect analysis are separate; empty observations do not prove an empty handler body.

Source steps: 16; effect analysis evaluated: 15, partial: 0, unavailable: 1. Counts include steps omitted from the displayed trace.

Collector observations for 15 source steps with known totals: observed: 66, emitted: 66, omitted: 0. Unavailable totals are excluded.

- Callable record unavailable for one or more source steps; those steps have no represented callable body.
- Effect collector totals unavailable; observed counts cover captured records only.

| Step | Callable record | Effect analysis | Collector totals | Observed | Emitted | Omitted |
|---|---|---|---|---:|---:|---:|
| `main` | `available` | `evaluated` | `available` | `7` | `7` | `0` |
| `argparse.ArgumentParser` | `not_applicable` | `not_applicable` | `not_applicable` | — | — | — |
| `parser.add_subparsers` | `not_applicable` | `not_applicable` | `not_applicable` | — | — | — |
| `commands.add_parser` | `not_applicable` | `not_applicable` | `not_applicable` | — | — | — |
| `register.add_argument` | `not_applicable` | `not_applicable` | `not_applicable` | — | — | — |
| `register.add_argument` | `not_applicable` | `not_applicable` | `not_applicable` | — | — | — |
| `register.add_argument` | `not_applicable` | `not_applicable` | `not_applicable` | — | — | — |
| `register.add_argument` | `not_applicable` | `not_applicable` | `not_applicable` | — | — | — |
| `commands.add_parser` | `not_applicable` | `not_applicable` | `not_applicable` | — | — | — |
| `commands.add_parser` | `not_applicable` | `not_applicable` | `not_applicable` | — | — | — |
| `takeover.add_argument` | `not_applicable` | `not_applicable` | `not_applicable` | — | — | — |
| `takeover.add_argument` | `not_applicable` | `not_applicable` | `not_applicable` | — | — | — |

```mermaid
flowchart LR
    s1["1. main"]
    s2["2. argparse.ArgumentParser"]
    s3["3. parser.add_subparsers"]
    s4["4. commands.add_parser"]
    s5["5. register.add_argument"]
    s6["6. register.add_argument"]
    s7["7. register.add_argument"]
    s8["8. register.add_argument"]
    s9["9. commands.add_parser"]
    s10["10. commands.add_parser"]
    s11["11. takeover.add_argument"]
    s12["12. takeover.add_argument"]
    s1 -. "argparse.ArgumentParser(description=__doc__)" .-> s2
    s1 -. "parser.add_subparsers(dest='command', required=True)" .-> s3
    s1 -. "commands.add_parser('enroll', help='Enroll using the PM key and the private grant file')" .-> s4
    s1 -. "register.add_argument('--server', required=True)" .-> s5
    s1 -. "register.add_argument('--pm-key-file', required=True, type=Path)" .-> s6
    s1 -. "register.add_argument('--grant-file', required=True, type=Path)" .-> s7
    s1 -. "register.add_argument('--handoff-digest', required=True)" .-> s8
    s1 -. "commands.add_parser('status', help='Read the current writing session and its generation')" .-> s9
    s1 -. "commands.add_parser('activate', help='Take control at the generation shown by status')" .-> s10
    s1 -. "takeover.add_argument('--expected-generation', required=True, type=int)" .-> s11
    s1 -. "takeover.add_argument('--session-file', required=True, type=Path)" .-> s12
    b0["output print"]
    s1 -. "output print" .-> b0
    click s1 "../modules/pm_harness.md"
    classDef boundary stroke:#b45309,stroke-dasharray: 4 2
    class b0 boundary
```

### Step data

| Step | Inputs | Reads | Writes | Returns |
|---|---|---|---|---|
| `main` | - | `Path`, `Path`, `Path`, `Path`, `json` | - | `none` |
| `argparse.ArgumentParser` | - | - | - | - |
| `parser.add_subparsers` | - | - | - | - |
| `commands.add_parser` | - | - | - | - |
| `register.add_argument` | - | - | - | - |
| `register.add_argument` | - | - | - | - |
| `register.add_argument` | - | - | - | - |
| `register.add_argument` | - | - | - | - |
| `commands.add_parser` | - | - | - | - |
| `commands.add_parser` | - | - | - | - |
| `takeover.add_argument` | - | - | - | - |
| `takeover.add_argument` | - | - | - | - |

### Call data

| From | To | Line | Call |
|---|---|---:|---|
| main | argparse.ArgumentParser | 113 | `argparse.ArgumentParser(description=__doc__)` |
| main | parser.add_subparsers | 114 | `parser.add_subparsers(dest='command', required=True)` |
| main | commands.add_parser | 115 | `commands.add_parser('enroll', help='Enroll using the PM key and the private grant file')` |
| main | register.add_argument | 116 | `register.add_argument('--server', required=True)` |
| main | register.add_argument | 117 | `register.add_argument('--pm-key-file', required=True, type=Path)` |
| main | register.add_argument | 118 | `register.add_argument('--grant-file', required=True, type=Path)` |
| main | register.add_argument | 119 | `register.add_argument('--handoff-digest', required=True)` |
| main | commands.add_parser | 120 | `commands.add_parser('status', help='Read the current writing session and its generation')` |
| main | commands.add_parser | 121 | `commands.add_parser('activate', help='Take control at the generation shown by status')` |
| main | takeover.add_argument | 122 | `takeover.add_argument('--expected-generation', required=True, type=int)` |
| main | takeover.add_argument | 123 | `takeover.add_argument('--session-file', required=True, type=Path)` |

### Boundary effects

| Kind | Target | Step | Line |
|---|---|---|---:|
| output | `print` | `main` | 135 |

### Static analysis gaps

| Kind | Step | Target | Line |
|---|---|---|---:|
| external_call | `main` | `argparse.ArgumentParser` | 113 |
| unresolved_call | `main` | `parser.add_subparsers` | 114 |
| unresolved_call | `main` | `commands.add_parser` | 115 |
| unresolved_call | `main` | `register.add_argument` | 116 |
| unresolved_call | `main` | `register.add_argument` | 117 |
| unresolved_call | `main` | `register.add_argument` | 118 |
| unresolved_call | `main` | `register.add_argument` | 119 |
| unresolved_call | `main` | `commands.add_parser` | 120 |
| unresolved_call | `main` | `commands.add_parser` | 121 |
| unresolved_call | `main` | `takeover.add_argument` | 122 |
| unresolved_call | `main` | `takeover.add_argument` | 123 |
| step_limit | `main` | `first 12 steps` | 0 |

## Behavior

This flow starts at `main` and is classified as `process`. The generated call and data-flow sections are bounded static projections; runtime conditions and side effects require source-level confirmation.
