# iteration_profiles

**Entry point:** `main` (`process`)
**Source:** [iteration_profiles](../modules/iteration_profiles.md)
**Modules touched:** [iteration_ci_jobs](../modules/iteration_ci_jobs.md), [iteration_hooks](../modules/iteration_hooks.md), [iteration_profiles](../modules/iteration_profiles.md)

**Related modules:** [iteration_hooks](../modules/iteration_hooks.md), [iteration_throttle](../modules/iteration_throttle.md)

## Call sequence

> Static overview in presentation order, not runtime execution order. Arrows retain captured callers; representative internal continuations and boundary examples precede repeated helper detail.

<!-- Auto-generated from static call edges. Dashed arrows are external or unresolved calls. Reviewed runtime conditions and side effects belong in Behavior. -->
```mermaid
sequenceDiagram
    participant p0 as main
    participant p1 as build_parser
    participant p2 as doctor
    participant p3 as load_profiles
    participant p4 as _read
    participant p5 as _git
    participant p6 as _same_service_origin
    participant p7 as hook_dependencies
    participant p8 as _name
    participant p9 as _strings
    participant p10 as _relative
    participant p11 as _bounded
    participant p12 as add_doctor_arguments
    participant p13 as _safe_origin
    participant p14 as _check
    participant p15 as _path
    participant p16 as _service_origin
    participant p17 as _capability_object
    participant p18 as ProfileError
    participant p19 as _diagnostic
    participant p20 as _binding
    participant p21 as Hold
    participant p22 as print
    participant p23 as build_parser().parse_args
    participant p24 as str (backend/app/cli/iteration_profiles.py:main)
    participant p25 as json.dumps
    participant p26 as item[…].upper
    participant p27 as argparse.ArgumentParser
    p0->>p1: build_parser
    p0->>p2: doctor
    p0->>p3: load_profiles
    p3->>p4: _read
    p2->>p5: _git
    p2->>p6: _same_service_origin
    p2->>p7: hook_dependencies
    p7->>p8: _name
    p7->>p9: _strings
    p7->>p10: _relative
    p7->>p11: _bounded
    p1->>p12: add_doctor_arguments
    p2->>p13: _safe_origin
    p2->>p14: _check
    p2->>p15: _path
    p2->>p16: _service_origin
    p2->>p17: _capability_object
    p2->>p18: ProfileError
    p2->>p19: _diagnostic
    p2->>p20: _binding
    p7->>p21: Hold
    p0-->>p22: print(str(...), file=sys.stderr)
    p0-->>p23: build_parser().parse_args(argv)
    p0-->>p24: str (backend/app/cli/iteration_profiles.py:main)(exc)
    p0-->>p22: print(json.dumps(...))
    p0-->>p25: json.dumps(result, indent=2)
    p0-->>p22: print(...)
    p0-->>p22: print(...)
    p0-->>p26: item[…].upper
    p1-->>p27: argparse.ArgumentParser(description=__doc__)
```

> Call sequence diagram shows 30 of 473 interactions; 443 omitted to keep the visualization within the 30-interaction and generated-diagram limits, with uncertain identities omitted rather than inferred.

> Captured boundary calls: external 7 of 208 (201 omitted); unresolved 2 of 197 (195 omitted). These counts cover the captured static trace.

Omitted captured detail, grouped by actual caller occurrence and target module:

| Caller | Parent step | Target module | Kind | Omitted interactions |
| --- | --- | --- | --- | --- |
| `backend/app/cli/iteration_profiles.py:build_parser` | 3 | - | unresolved | 2 |
| `backend/app/cli/iteration_profiles.py:add_doctor_arguments` | 7 | - | unresolved | 5 |
| `backend/app/cli/iteration_profiles.py:add_doctor_arguments` | 7 | - | external | 1 |
| `backend/app/cli/iteration_profiles.py:doctor` | 14 | - | unresolved | 152 |
| `backend/app/cli/iteration_profiles.py:doctor` | 14 | - | external | 154 |
| `backend/app/cli/iteration_profiles.py:_git` | 27 | - | external | 2 |
| `backend/app/cli/iteration_profiles.py:_git` | 27 | [backend/app/cli/iteration_profiles.py](../modules/iteration_profiles.md) | internal | 1 |
| `backend/app/cli/iteration_profiles.py:_git` | 27 | - | unresolved | 1 |
> Omission summary shows 8 of 43 groups; 35 further groups are not expanded here. Counts above include all omitted interactions.
> Detailed flow queries retain their own coverage and limits; omitted paths may execute at runtime.

## Data flow

<!-- Auto-generated static analysis. Treat values and boundaries as best-effort hints, not runtime proof. -->

### Analysis coverage

**Effect analysis partially available.** Flow assembly and source effect analysis are separate; empty observations do not prove an empty handler body.

Source steps: 69; effect analysis evaluated: 55, partial: 1, unavailable: 13. Counts include steps omitted from the displayed trace.

Collector observations for 56 source steps with known totals: observed: 299, emitted: 278, omitted: 21. Unavailable totals are excluded.

- Callable record unavailable for one or more source steps; those steps have no represented callable body.
- Effect collector omitted observations before flow assembly; displayed effects are partial.
- Effect collector totals unavailable; observed counts cover captured records only.

| Step | Callable record | Effect analysis | Collector totals | Observed | Emitted | Omitted |
|---|---|---|---|---:|---:|---:|
| `main` | `available` | `evaluated` | `available` | `11` | `11` | `0` |
| `build_parser().parse_args` | `not_applicable` | `not_applicable` | `not_applicable` | — | — | — |
| `build_parser` | `available` | `evaluated` | `available` | `1` | `1` | `0` |
| `argparse.ArgumentParser` | `not_applicable` | `not_applicable` | `not_applicable` | — | — | — |
| `parser.add_subparsers` | `not_applicable` | `not_applicable` | `not_applicable` | — | — | — |
| `commands.add_parser` | `not_applicable` | `not_applicable` | `not_applicable` | — | — | — |
| `add_doctor_arguments` | `available` | `evaluated` | `available` | `4` | `4` | `0` |
| `parser.add_argument` | `not_applicable` | `not_applicable` | `not_applicable` | — | — | — |
| `Path.cwd` | `not_applicable` | `not_applicable` | `not_applicable` | — | — | — |
| `parser.add_argument` | `not_applicable` | `not_applicable` | `not_applicable` | — | — | — |
| `parser.add_argument` | `not_applicable` | `not_applicable` | `not_applicable` | — | — | — |
| `parser.add_argument` | `not_applicable` | `not_applicable` | `not_applicable` | — | — | — |

```mermaid
flowchart LR
    s1["1. main"]
    s2["2. build_parser().parse_args"]
    s3["3. build_parser"]
    s4["4. argparse.ArgumentParser"]
    s5["5. parser.add_subparsers"]
    s6["6. commands.add_parser"]
    s7["7. add_doctor_arguments"]
    s8["8. parser.add_argument"]
    s9["9. Path.cwd"]
    s10["10. parser.add_argument"]
    s11["11. parser.add_argument"]
    s12["12. parser.add_argument"]
    s1 -. "build_parser().parse_args(argv)" .-> s2
    s1 -->|"build_parser(data not statically known)"| s3
    s3 -. "argparse.ArgumentParser(description=__doc__)" .-> s4
    s3 -. "parser.add_subparsers(dest='command', required=True)" .-> s5
    s3 -. "commands.add_parser('doctor', help='inspect repository, live WorkChord and host profiles')" .-> s6
    s3 -->|"add_doctor_arguments(check)"| s7
    s7 -. "parser.add_argument('--repository', type=Path, default=Path.cwd(...))" .-> s8
    s7 -. "Path.cwd(data not statically known)" .-> s9
    s7 -. "parser.add_argument('--instance-profile', type=Path)" .-> s10
    s7 -. "parser.add_argument('--host-profile', type=Path)" .-> s11
    s7 -. "parser.add_argument('--probe-models', action='store_true', help='invoke configured role-bound harness probes')" .-> s12
    b0["output print"]
    s1 -. "output print" .-> b0
    b1["output print"]
    s1 -. "output print" .-> b1
    b2["output print"]
    s1 -. "output print" .-> b2
    b3["output print"]
    s1 -. "output print" .-> b3
    click s1 "../modules/iteration_profiles.md"
    click s3 "../modules/iteration_profiles.md"
    click s7 "../modules/iteration_profiles.md"
    classDef boundary stroke:#b45309,stroke-dasharray: 4 2
    class b0 boundary
    class b1 boundary
    class b2 boundary
    class b3 boundary
```

### Step data

| Step | Inputs | Reads | Writes | Returns |
|---|---|---|---|---|
| `main` | `argv: list[str] \| None`, `http_get`, `run` | `ProfileError`, `sys` | - | `2`, `...` |
| `build_parser().parse_args` | - | - | - | - |
| `build_parser` | - | - | - | `parser` |
| `argparse.ArgumentParser` | - | - | - | - |
| `parser.add_subparsers` | - | - | - | - |
| `commands.add_parser` | - | - | - | - |
| `add_doctor_arguments` | `parser: argparse.ArgumentParser` | `Path`, `Path`, `Path` | - | - |
| `parser.add_argument` | - | - | - | - |
| `Path.cwd` | - | - | - | - |
| `parser.add_argument` | - | - | - | - |
| `parser.add_argument` | - | - | - | - |
| `parser.add_argument` | - | - | - | - |

### Call data

| From | To | Line | Call |
|---|---|---:|---|
| main | build_parser().parse_args | 610 | `build_parser().parse_args(argv)` |
| main | build_parser | 610 | `build_parser(data not statically known)` |
| build_parser | argparse.ArgumentParser | 593 | `argparse.ArgumentParser(description=__doc__)` |
| build_parser | parser.add_subparsers | 594 | `parser.add_subparsers(dest='command', required=True)` |
| build_parser | commands.add_parser | 595 | `commands.add_parser('doctor', help='inspect repository, live WorkChord and host profiles')` |
| build_parser | add_doctor_arguments | 596 | `add_doctor_arguments(check)` |
| add_doctor_arguments | parser.add_argument | 602 | `parser.add_argument('--repository', type=Path, default=Path.cwd(...))` |
| add_doctor_arguments | Path.cwd | 602 | `Path.cwd(data not statically known)` |
| add_doctor_arguments | parser.add_argument | 603 | `parser.add_argument('--instance-profile', type=Path)` |
| add_doctor_arguments | parser.add_argument | 604 | `parser.add_argument('--host-profile', type=Path)` |
| add_doctor_arguments | parser.add_argument | 605 | `parser.add_argument('--probe-models', action='store_true', help='invoke configured role-bound harness probes')` |

### Boundary effects

| Kind | Target | Step | Line |
|---|---|---|---:|
| output | `print` | `main` | 615 |
| output | `print` | `main` | 618 |
| output | `print` | `main` | 620 |
| output | `print` | `main` | 622 |

### Static analysis gaps

| Kind | Step | Target | Line |
|---|---|---|---:|
| unresolved_call | `main` | `build_parser().parse_args` | 610 |
| external_call | `build_parser` | `argparse.ArgumentParser` | 593 |
| unresolved_call | `build_parser` | `parser.add_subparsers` | 594 |
| unresolved_call | `build_parser` | `commands.add_parser` | 595 |
| unresolved_call | `add_doctor_arguments` | `parser.add_argument` | 602 |
| external_call | `add_doctor_arguments` | `Path.cwd` | 602 |
| unresolved_call | `add_doctor_arguments` | `parser.add_argument` | 603 |
| unresolved_call | `add_doctor_arguments` | `parser.add_argument` | 604 |
| unresolved_call | `add_doctor_arguments` | `parser.add_argument` | 605 |
| step_limit | `main` | `first 12 steps` | 0 |

## Behavior

The doctor reports readiness for requested stages using the repository, instance, and host profiles together with authenticated WorkChord capabilities. Verification also requires the PM roster to confirm an eligible reviewer with the configured model binding. Requested publication, merge, and deployment are reported as blocked because the doctor cannot verify external approval. Model probes are opt-in and confirm an invocation only when the runtime returns the configured alias and the exact challenge response.
