# iteration_publish

**Entry point:** `main` (`process`)
**Source:** [iteration_publish](../modules/iteration_publish.md)
**Modules touched:** [iteration_ci](../modules/iteration_ci.md), [iteration_ci_jobs](../modules/iteration_ci_jobs.md), [iteration_profiles](../modules/iteration_profiles.md), [iteration_publish](../modules/iteration_publish.md)

**Related modules:** [iteration_ci](../modules/iteration_ci.md), [iteration_profiles](../modules/iteration_profiles.md), [schemas_agent](../modules/schemas_agent.md)

## Call sequence

> Static overview in presentation order, not runtime execution order. Arrows retain captured callers; representative internal continuations and boundary examples precede repeated helper detail.

<!-- Auto-generated from static call edges. Dashed arrows are external or unresolved calls. Reviewed runtime conditions and side effects belong in Behavior. -->
```mermaid
sequenceDiagram
    participant p0 as main (backend/app/cli/iteration_publish.py)
    participant p1 as build_parser (backend/app/cli/iteration_publish.py)
    participant p2 as project_ci_jobs
    participant p3 as aggregate_components
    participant p4 as collect_qualification
    participant p5 as coordinator_readback
    participant p6 as main (backend/app/cli/iteration_profiles.py)
    participant p7 as publish
    participant p8 as Hold
    participant p9 as _write_atomic
    participant p10 as load_json
    participant p11 as digest
    participant p12 as _journal_lock
    participant p13 as build_parser (backend/app/cli/iteration_profiles.py)
    participant p14 as _coordinator_readback
    participant p15 as doctor
    participant p16 as _publish
    participant p17 as _member
    participant p18 as load_profiles
    participant p19 as _workflow_checks
    participant p20 as committed_source_digest
    participant p21 as verify_job_evidence
    participant p22 as validate_ci_receipt
    participant p23 as _read
    participant p24 as _git (backend/app/cli/iteration_publish.py)
    participant p25 as _endpoint
    participant p26 as _git (backend/app/cli/iteration_profiles.py)
    participant p27 as _check_remote
    participant p28 as _verify_file
    participant p29 as print (backend/app/cli/iteration_publish.py:main)
    participant p30 as build_parser().parse_args (backend/app/cli/iteration_publish.py:main)
    p0->>p1: build_parser (backend/app/cli/iteration_publish.py)
    p0->>p2: project_ci_jobs
    p0->>p3: aggregate_components
    p0->>p4: collect_qualification
    p0->>p5: coordinator_readback
    p0->>p6: main (backend/app/cli/iteration_profiles.py)
    p0->>p7: publish
    p0->>p8: Hold
    p0->>p9: _write_atomic
    p0->>p10: load_json
    p0->>p11: digest
    p5->>p12: _journal_lock
    p6->>p13: build_parser (backend/app/cli/iteration_profiles.py)
    p5->>p14: _coordinator_readback
    p6->>p15: doctor
    p7->>p16: _publish
    p4->>p17: _member
    p6->>p18: load_profiles
    p2->>p19: _workflow_checks
    p4->>p20: committed_source_digest
    p4->>p21: verify_job_evidence
    p21->>p22: validate_ci_receipt
    p18->>p23: _read
    p16->>p24: _git (backend/app/cli/iteration_publish.py)
    p14->>p25: _endpoint
    p15->>p26: _git (backend/app/cli/iteration_profiles.py)
    p16->>p27: _check_remote
    p21->>p28: _verify_file
    p0-->>p29: print (backend/app/cli/iteration_publish.py:main)(json.dumps(...))
    p0-->>p30: build_parser().parse_args (backend/app/cli/iteration_publish.py:main)(argv)
```

> Call sequence diagram shows 30 of 1014 interactions; 984 omitted to keep the visualization within the 30-interaction and generated-diagram limits, with uncertain identities omitted rather than inferred.

> Captured boundary calls: external 1 of 330 (329 omitted); unresolved 1 of 433 (432 omitted). These counts cover the captured static trace.

Omitted captured detail, grouped by actual caller occurrence and target module:

| Caller | Parent step | Target module | Kind | Omitted interactions |
| --- | --- | --- | --- | --- |
| `backend/app/cli/iteration_publish.py:build_parser` | 3 | - | external | 4 |
| `backend/app/cli/iteration_publish.py:build_parser` | 3 | - | unresolved | 22 |
| `backend/app/cli/iteration_publish.py:build_parser` | 3 | [backend/app/cli/iteration_profiles.py](../modules/iteration_profiles.md) | internal | 1 |
| `backend/app/cli/iteration_profiles.py:add_doctor_arguments` | 30 | - | unresolved | 5 |
| `backend/app/cli/iteration_profiles.py:add_doctor_arguments` | 30 | - | external | 1 |
| `backend/app/cli/iteration_ci.py:project_ci_jobs` | 37 | - | unresolved | 6 |
| `backend/app/cli/iteration_ci.py:project_ci_jobs` | 37 | [backend/app/cli/iteration_ci.py](../modules/iteration_ci.md) | internal | 3 |
| `backend/app/cli/iteration_ci.py:_git_bytes` | 40 | - | external | 1 |
> Omission summary shows 8 of 137 groups; 129 further groups are not expanded here. Counts above include all omitted interactions.
> Detailed flow queries retain their own coverage and limits; omitted paths may execute at runtime.

## Data flow

<!-- Auto-generated static analysis. Treat values and boundaries as best-effort hints, not runtime proof. -->

### Analysis coverage

**Effect analysis partially available.** Flow assembly and source effect analysis are separate; empty observations do not prove an empty handler body.

Source steps: 252; effect analysis evaluated: 129, partial: 4, unavailable: 119. Counts include steps omitted from the displayed trace.

Collector observations for 133 source steps with known totals: observed: 698, emitted: 673, omitted: 25. Unavailable totals are excluded.

- Callable record unavailable for one or more source steps; those steps have no represented callable body.
- Effect collector omitted observations before flow assembly; displayed effects are partial.
- Effect collector totals unavailable; observed counts cover captured records only.

| Step | Callable record | Effect analysis | Collector totals | Observed | Emitted | Omitted |
|---|---|---|---|---:|---:|---:|
| `main (backend/app/cli/iteration_publish.py)` | `available` | `evaluated` | `available` | `26` | `26` | `0` |
| `build_parser().parse_args (backend/app/cli/iteration_publish.py:main)` | `not_applicable` | `not_applicable` | `not_applicable` | — | — | — |
| `build_parser (backend/app/cli/iteration_publish.py)` | `available` | `partial` | `available` | `10` | `9` | `1` |
| `argparse.ArgumentParser (backend/app/cli/iteration_publish.py:build_parser)` | `not_applicable` | `not_applicable` | `not_applicable` | — | — | — |
| `parser.add_subparsers (backend/app/cli/iteration_publish.py:build_parser)` | `not_applicable` | `not_applicable` | `not_applicable` | — | — | — |
| `commands.add_parser (backend/app/cli/iteration_publish.py:build_parser)` | `not_applicable` | `not_applicable` | `not_applicable` | — | — | — |
| `command.add_argument` | `not_applicable` | `not_applicable` | `not_applicable` | — | — | — |
| `Path.cwd (backend/app/cli/iteration_publish.py:build_parser)` | `not_applicable` | `not_applicable` | `not_applicable` | — | — | — |
| `command.add_argument` | `not_applicable` | `not_applicable` | `not_applicable` | — | — | — |
| `command.add_argument` | `not_applicable` | `not_applicable` | `not_applicable` | — | — | — |
| `command.add_argument` | `not_applicable` | `not_applicable` | `not_applicable` | — | — | — |
| `command.add_argument` | `not_applicable` | `not_applicable` | `not_applicable` | — | — | — |

```mermaid
flowchart LR
    s1["1. main (backend/app/cli/iteration_publish.py)"]
    s2["2. build_parser().parse_args (backend/app/cli/iteration_publish.py:main)"]
    s3["3. build_parser (backend/app/cli/iteration_publish.py)"]
    s4["4. argparse.ArgumentParser (backend/app/cli/iteration_publish.py:build_parser)"]
    s5["5. parser.add_subparsers (backend/app/cli/iteration_publish.py:build_parser)"]
    s6["6. commands.add_parser (backend/app/cli/iteration_publish.py:build_parser)"]
    s7["7. command.add_argument"]
    s8["8. Path.cwd (backend/app/cli/iteration_publish.py:build_parser)"]
    s9["9. command.add_argument"]
    s10["10. command.add_argument"]
    s11["11. command.add_argument"]
    s12["12. command.add_argument"]
    s1 -. "build_parser().parse_args (backend/app/cli/iteration_publish.py:main)(argv)" .-> s2
    s1 -->|"build_parser (backend/app/cli/iteration_publish.py)(data not statically known)"| s3
    s3 -. "argparse.ArgumentParser (backend/app/cli/iteration_publish.py:build_parser)(description=__doc__)" .-> s4
    s3 -. "parser.add_subparsers (backend/app/cli/iteration_publish.py:build_parser)(dest='command', required=True)" .-> s5
    s3 -. "commands.add_parser (backend/app/cli/iteration_publish.py:build_parser)(name, help='Prepare or reconcile one exact candidate')" .-> s6
    s3 -. "command.add_argument('--repository-root', type=Path, default=Path.cwd(...))" .-> s7
    s3 -. "Path.cwd (backend/app/cli/iteration_publish.py:build_parser)(data not statically known)" .-> s8
    s3 -. "command.add_argument('--authorization', type=Path, required=True)" .-> s9
    s3 -. "command.add_argument('--ci-receipt', type=Path, required=True)" .-> s10
    s3 -. "command.add_argument('--submission', type=Path, required=True)" .-> s11
    s3 -. "command.add_argument('--journal', type=Path, required=True)" .-> s12
    b0["output print"]
    s1 -. "output print" .-> b0
    b1["output print"]
    s1 -. "output print" .-> b1
    b2["mutation doctor_args.extend"]
    s1 -. "mutation doctor_args.extend" .-> b2
    b3["mutation doctor_args.extend"]
    s1 -. "mutation doctor_args.extend" .-> b3
    b4["mutation doctor_args.append"]
    s1 -. "mutation doctor_args.append" .-> b4
    b5["output print"]
    s1 -. "output print" .-> b5
    b6["output print"]
    s1 -. "output print" .-> b6
    b7["output print"]
    s1 -. "output print" .-> b7
    click s1 "../modules/iteration_publish.md"
    click s3 "../modules/iteration_publish.md"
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
| `main (backend/app/cli/iteration_publish.py)` | `argv: list[str] \| None`, `doctor_http_get` | `httpx`, `sqlite3`, `subprocess`, `sys`, `Hold`, `sys`, `httpx`, `sys` | - | `0`, `0`, `coordinator_readback(...)`, `profiles_main(...)`, `publish(...)`, `2`, `2`, `2` |
| `build_parser().parse_args (backend/app/cli/iteration_publish.py:main)` | - | - | - | - |
| `build_parser (backend/app/cli/iteration_publish.py)` | - | `Path`, `Path`, `Path`, `Path`, `Path`, `Path`, `Path`, `Path` | - | `parser` |
| `argparse.ArgumentParser (backend/app/cli/iteration_publish.py:build_parser)` | - | - | - | - |
| `parser.add_subparsers (backend/app/cli/iteration_publish.py:build_parser)` | - | - | - | - |
| `commands.add_parser (backend/app/cli/iteration_publish.py:build_parser)` | - | - | - | - |
| `command.add_argument` | - | - | - | - |
| `Path.cwd (backend/app/cli/iteration_publish.py:build_parser)` | - | - | - | - |
| `command.add_argument` | - | - | - | - |
| `command.add_argument` | - | - | - | - |
| `command.add_argument` | - | - | - | - |
| `command.add_argument` | - | - | - | - |

### Call data

| From | To | Line | Call |
|---|---|---:|---|
| main (backend/app/cli/iteration_publish.py) | build_parser().parse_args (backend/app/cli/iteration_publish.py:main) | 687 | `build_parser().parse_args(argv)` |
| main (backend/app/cli/iteration_publish.py) | build_parser (backend/app/cli/iteration_publish.py) | 687 | `build_parser(data not statically known)` |
| build_parser (backend/app/cli/iteration_publish.py) | argparse.ArgumentParser (backend/app/cli/iteration_publish.py:build_parser) | 657 | `argparse.ArgumentParser(description=__doc__)` |
| build_parser (backend/app/cli/iteration_publish.py) | parser.add_subparsers (backend/app/cli/iteration_publish.py:build_parser) | 658 | `parser.add_subparsers(dest='command', required=True)` |
| build_parser (backend/app/cli/iteration_publish.py) | commands.add_parser (backend/app/cli/iteration_publish.py:build_parser) | 660 | `commands.add_parser(name, help='Prepare or reconcile one exact candidate')` |
| build_parser (backend/app/cli/iteration_publish.py) | command.add_argument | 661 | `command.add_argument('--repository-root', type=Path, default=Path.cwd(...))` |
| build_parser (backend/app/cli/iteration_publish.py) | Path.cwd (backend/app/cli/iteration_publish.py:build_parser) | 661 | `Path.cwd(data not statically known)` |
| build_parser (backend/app/cli/iteration_publish.py) | command.add_argument | 662 | `command.add_argument('--authorization', type=Path, required=True)` |
| build_parser (backend/app/cli/iteration_publish.py) | command.add_argument | 663 | `command.add_argument('--ci-receipt', type=Path, required=True)` |
| build_parser (backend/app/cli/iteration_publish.py) | command.add_argument | 664 | `command.add_argument('--submission', type=Path, required=True)` |
| build_parser (backend/app/cli/iteration_publish.py) | command.add_argument | 665 | `command.add_argument('--journal', type=Path, required=True)` |

### Boundary effects

| Kind | Target | Step | Line |
|---|---|---|---:|
| output | `print` | `main` | 692 |
| output | `print` | `main` | 707 |
| mutation | `doctor_args.extend` | `main` | 714 |
| mutation | `doctor_args.extend` | `main` | 716 |
| mutation | `doctor_args.append` | `main` | 718 |
| output | `print` | `main` | 722 |
| output | `print` | `main` | 725 |
| output | `print` | `main` | 728 |

### Static analysis gaps

| Kind | Step | Target | Line |
|---|---|---|---:|
| unresolved_call | `main` | `build_parser().parse_args` | 687 |
| external_call | `build_parser` | `argparse.ArgumentParser` | 657 |
| unresolved_call | `build_parser` | `parser.add_subparsers` | 658 |
| unresolved_call | `build_parser` | `commands.add_parser` | 660 |
| unresolved_call | `build_parser` | `command.add_argument` | 661 |
| external_call | `build_parser` | `Path.cwd` | 661 |
| unresolved_call | `build_parser` | `command.add_argument` | 662 |
| unresolved_call | `build_parser` | `command.add_argument` | 663 |
| unresolved_call | `build_parser` | `command.add_argument` | 664 |
| unresolved_call | `build_parser` | `command.add_argument` | 665 |
| step_limit | `main` | `first 12 steps` | 0 |

## Behavior

The local publish command binds an authorized repository, target branch, candidate commit and CI qualification to a durable journal before the GitHub write. On restart it reconciles the recorded candidate and reuses the worker submission key. The worker records criterion evidence and links under its assignment fence. A coordinator using a separate credential can then read the current canonical task and its evidence.

`workchord-iteration doctor` delegates to the profile doctor and returns its exit status before entering the publication workflow. It forwards the checkout location, any supplied instance and host profiles, the output format, and the optional model probe setting.
