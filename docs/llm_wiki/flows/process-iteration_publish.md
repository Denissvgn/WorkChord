# iteration_publish

**Entry point:** `main` (`process`)
**Source:** [iteration_publish](../modules/iteration_publish.md)
**Modules touched:** [iteration_ci](../modules/iteration_ci.md), [iteration_ci_jobs](../modules/iteration_ci_jobs.md), [iteration_publish](../modules/iteration_publish.md)

**Related modules:** [iteration_ci](../modules/iteration_ci.md), [schemas_agent](../modules/schemas_agent.md)

## Call sequence

> Static overview in presentation order, not runtime execution order. Arrows retain captured callers; representative internal continuations and boundary examples precede repeated helper detail.

<!-- Auto-generated from static call edges. Dashed arrows are external or unresolved calls. Reviewed runtime conditions and side effects belong in Behavior. -->
```mermaid
sequenceDiagram
    participant p0 as main
    participant p1 as project_ci_jobs
    participant p2 as aggregate_components
    participant p3 as collect_qualification
    participant p4 as coordinator_readback
    participant p5 as publish
    participant p6 as build_parser
    participant p7 as Hold
    participant p8 as _write_atomic
    participant p9 as load_json
    participant p10 as digest
    participant p11 as _journal_lock
    participant p12 as _coordinator_readback
    participant p13 as _publish
    participant p14 as _member
    participant p15 as _workflow_checks
    participant p16 as committed_source_digest
    participant p17 as verify_job_evidence
    participant p18 as validate_ci_receipt
    participant p19 as _git
    participant p20 as _endpoint
    participant p21 as _check_remote
    participant p22 as _verify_file
    participant p23 as _check_upstream
    participant p24 as _completed_run
    participant p25 as execution_plan
    participant p26 as project_ci_contract
    participant p27 as verify_qualification
    participant p28 as _verify_native_result
    participant p29 as print (backend/app/cli/iteration_publish.py:main)
    participant p30 as build_parser().parse_args
    p0->>p1: project_ci_jobs
    p0->>p2: aggregate_components
    p0->>p3: collect_qualification
    p0->>p4: coordinator_readback
    p0->>p5: publish
    p0->>p6: build_parser
    p0->>p7: Hold
    p0->>p8: _write_atomic
    p0->>p9: load_json
    p0->>p10: digest
    p4->>p11: _journal_lock
    p4->>p12: _coordinator_readback
    p5->>p13: _publish
    p3->>p14: _member
    p1->>p15: _workflow_checks
    p3->>p16: committed_source_digest
    p3->>p17: verify_job_evidence
    p17->>p18: validate_ci_receipt
    p13->>p19: _git
    p12->>p20: _endpoint
    p13->>p21: _check_remote
    p17->>p22: _verify_file
    p13->>p23: _check_upstream
    p17->>p24: _completed_run
    p17->>p25: execution_plan
    p13->>p26: project_ci_contract
    p13->>p27: verify_qualification
    p17->>p28: _verify_native_result
    p0-->>p29: print (backend/app/cli/iteration_publish.py:main)(json.dumps(...))
    p0-->>p30: build_parser().parse_args(argv)
```

> Call sequence diagram shows 30 of 573 interactions; 543 omitted to keep the visualization within the 30-interaction and generated-diagram limits, with uncertain identities omitted rather than inferred.

> Captured boundary calls: external 1 of 131 (130 omitted); unresolved 1 of 238 (237 omitted). These counts cover the captured static trace.

Omitted captured detail, grouped by actual caller occurrence and target module:

| Caller | Parent step | Target module | Kind | Omitted interactions |
| --- | --- | --- | --- | --- |
| `backend/app/cli/iteration_publish.py:build_parser` | 3 | - | external | 4 |
| `backend/app/cli/iteration_publish.py:build_parser` | 3 | - | unresolved | 21 |
| `backend/app/cli/iteration_ci.py:project_ci_jobs` | 29 | - | unresolved | 6 |
| `backend/app/cli/iteration_ci.py:project_ci_jobs` | 29 | [backend/app/cli/iteration_ci.py](../modules/iteration_ci.md) | internal | 3 |
| `backend/app/cli/iteration_ci.py:_git_bytes` | 32 | - | external | 1 |
| `backend/app/cli/iteration_ci.py:_workflow_checks` | 37 | [backend/app/cli/iteration_ci_jobs.py](../modules/iteration_ci_jobs.md) | internal | 10 |
| `backend/app/cli/iteration_ci.py:_workflow_checks` | 37 | - | external | 11 |
| `backend/app/cli/iteration_ci.py:_workflow_checks` | 37 | - | unresolved | 11 |
> Omission summary shows 8 of 102 groups; 94 further groups are not expanded here. Counts above include all omitted interactions.
> Detailed flow queries retain their own coverage and limits; omitted paths may execute at runtime.

## Data flow

<!-- Auto-generated static analysis. Treat values and boundaries as best-effort hints, not runtime proof. -->

### Analysis coverage

**Effect analysis partially available.** Flow assembly and source effect analysis are separate; empty observations do not prove an empty handler body.

Source steps: 205; effect analysis evaluated: 87, partial: 3, unavailable: 115. Counts include steps omitted from the displayed trace.

Collector observations for 90 source steps with known totals: observed: 425, emitted: 421, omitted: 4. Unavailable totals are excluded.

- Callable record unavailable for one or more source steps; those steps have no represented callable body.
- Effect collector omitted observations before flow assembly; displayed effects are partial.
- Effect collector totals unavailable; observed counts cover captured records only.

| Step | Callable record | Effect analysis | Collector totals | Observed | Emitted | Omitted |
|---|---|---|---|---:|---:|---:|
| `main` | `available` | `evaluated` | `available` | `21` | `21` | `0` |
| `build_parser().parse_args` | `not_applicable` | `not_applicable` | `not_applicable` | — | — | — |
| `build_parser` | `available` | `partial` | `available` | `10` | `9` | `1` |
| `argparse.ArgumentParser` | `not_applicable` | `not_applicable` | `not_applicable` | — | — | — |
| `parser.add_subparsers` | `not_applicable` | `not_applicable` | `not_applicable` | — | — | — |
| `commands.add_parser` | `not_applicable` | `not_applicable` | `not_applicable` | — | — | — |
| `command.add_argument` | `not_applicable` | `not_applicable` | `not_applicable` | — | — | — |
| `Path.cwd` | `not_applicable` | `not_applicable` | `not_applicable` | — | — | — |
| `command.add_argument` | `not_applicable` | `not_applicable` | `not_applicable` | — | — | — |
| `command.add_argument` | `not_applicable` | `not_applicable` | `not_applicable` | — | — | — |
| `command.add_argument` | `not_applicable` | `not_applicable` | `not_applicable` | — | — | — |
| `command.add_argument` | `not_applicable` | `not_applicable` | `not_applicable` | — | — | — |

```mermaid
flowchart LR
    s1["1. main"]
    s2["2. build_parser().parse_args"]
    s3["3. build_parser"]
    s4["4. argparse.ArgumentParser"]
    s5["5. parser.add_subparsers"]
    s6["6. commands.add_parser"]
    s7["7. command.add_argument"]
    s8["8. Path.cwd"]
    s9["9. command.add_argument"]
    s10["10. command.add_argument"]
    s11["11. command.add_argument"]
    s12["12. command.add_argument"]
    s1 -. "build_parser().parse_args(argv)" .-> s2
    s1 -->|"build_parser(data not statically known)"| s3
    s3 -. "argparse.ArgumentParser(description=__doc__)" .-> s4
    s3 -. "parser.add_subparsers(dest='command', required=True)" .-> s5
    s3 -. "commands.add_parser(name, help='Prepare or reconcile one exact candidate')" .-> s6
    s3 -. "command.add_argument('--repository-root', type=Path, default=Path.cwd(...))" .-> s7
    s3 -. "Path.cwd(data not statically known)" .-> s8
    s3 -. "command.add_argument('--authorization', type=Path, required=True)" .-> s9
    s3 -. "command.add_argument('--ci-receipt', type=Path, required=True)" .-> s10
    s3 -. "command.add_argument('--submission', type=Path, required=True)" .-> s11
    s3 -. "command.add_argument('--journal', type=Path, required=True)" .-> s12
    b0["output print"]
    s1 -. "output print" .-> b0
    b1["output print"]
    s1 -. "output print" .-> b1
    b2["output print"]
    s1 -. "output print" .-> b2
    b3["output print"]
    s1 -. "output print" .-> b3
    b4["output print"]
    s1 -. "output print" .-> b4
    click s1 "../modules/iteration_publish.md"
    click s3 "../modules/iteration_publish.md"
    classDef boundary stroke:#b45309,stroke-dasharray: 4 2
    class b0 boundary
    class b1 boundary
    class b2 boundary
    class b3 boundary
    class b4 boundary
```

### Step data

| Step | Inputs | Reads | Writes | Returns |
|---|---|---|---|---|
| `main` | `argv: list[str] \| None` | `httpx`, `sqlite3`, `subprocess`, `sys`, `Hold`, `sys`, `httpx`, `sys` | - | `0`, `0`, `coordinator_readback(...)`, `publish(...)`, `2`, `2`, `2` |
| `build_parser().parse_args` | - | - | - | - |
| `build_parser` | - | `Path`, `Path`, `Path`, `Path`, `Path`, `Path`, `Path`, `Path` | - | `parser` |
| `argparse.ArgumentParser` | - | - | - | - |
| `parser.add_subparsers` | - | - | - | - |
| `commands.add_parser` | - | - | - | - |
| `command.add_argument` | - | - | - | - |
| `Path.cwd` | - | - | - | - |
| `command.add_argument` | - | - | - | - |
| `command.add_argument` | - | - | - | - |
| `command.add_argument` | - | - | - | - |
| `command.add_argument` | - | - | - | - |

### Call data

| From | To | Line | Call |
|---|---|---:|---|
| main | build_parser().parse_args | 684 | `build_parser().parse_args(argv)` |
| main | build_parser | 684 | `build_parser(data not statically known)` |
| build_parser | argparse.ArgumentParser | 656 | `argparse.ArgumentParser(description=__doc__)` |
| build_parser | parser.add_subparsers | 657 | `parser.add_subparsers(dest='command', required=True)` |
| build_parser | commands.add_parser | 659 | `commands.add_parser(name, help='Prepare or reconcile one exact candidate')` |
| build_parser | command.add_argument | 660 | `command.add_argument('--repository-root', type=Path, default=Path.cwd(...))` |
| build_parser | Path.cwd | 660 | `Path.cwd(data not statically known)` |
| build_parser | command.add_argument | 661 | `command.add_argument('--authorization', type=Path, required=True)` |
| build_parser | command.add_argument | 662 | `command.add_argument('--ci-receipt', type=Path, required=True)` |
| build_parser | command.add_argument | 663 | `command.add_argument('--submission', type=Path, required=True)` |
| build_parser | command.add_argument | 664 | `command.add_argument('--journal', type=Path, required=True)` |

### Boundary effects

| Kind | Target | Step | Line |
|---|---|---|---:|
| output | `print` | `main` | 689 |
| output | `print` | `main` | 704 |
| output | `print` | `main` | 710 |
| output | `print` | `main` | 713 |
| output | `print` | `main` | 716 |

### Static analysis gaps

| Kind | Step | Target | Line |
|---|---|---|---:|
| unresolved_call | `main` | `build_parser().parse_args` | 684 |
| external_call | `build_parser` | `argparse.ArgumentParser` | 656 |
| unresolved_call | `build_parser` | `parser.add_subparsers` | 657 |
| unresolved_call | `build_parser` | `commands.add_parser` | 659 |
| unresolved_call | `build_parser` | `command.add_argument` | 660 |
| external_call | `build_parser` | `Path.cwd` | 660 |
| unresolved_call | `build_parser` | `command.add_argument` | 661 |
| unresolved_call | `build_parser` | `command.add_argument` | 662 |
| unresolved_call | `build_parser` | `command.add_argument` | 663 |
| unresolved_call | `build_parser` | `command.add_argument` | 664 |
| step_limit | `main` | `first 12 steps` | 0 |

## Behavior

The local publish command binds an authorized repository, target branch, candidate commit and CI qualification to a durable journal before the GitHub write. On restart it reconciles the recorded candidate and reuses the worker submission key. The worker records criterion evidence and links under its assignment fence. A coordinator using a separate credential can then read the current canonical task and its evidence.
