# check_plan

**Entry point:** `main` (`process`)
**Source:** [check_plan](../modules/check_plan.md)
**Modules touched:** [check_plan](../modules/check_plan.md), [ci_scope](../modules/ci_scope.md), [iteration_ci](../modules/iteration_ci.md), [iteration_ci_jobs](../modules/iteration_ci_jobs.md)

**Related modules:** [iteration_ci_jobs](../modules/iteration_ci_jobs.md)

## Call sequence

> Static overview in presentation order, not runtime execution order. Arrows retain captured callers; representative internal continuations and boundary examples precede repeated helper detail.

<!-- Auto-generated from static call edges. Dashed arrows are external or unresolved calls. Reviewed runtime conditions and side effects belong in Behavior. -->
```mermaid
sequenceDiagram
    participant p0 as main
    participant p1 as build
    participant p2 as parse_args
    participant p3 as summary
    participant p4 as documentation_scope
    participant p5 as _workflow_checks
    participant p6 as aggregate_components
    participant p7 as job_checks
    participant p8 as execution_plan
    participant p9 as inventory_documents
    participant p10 as docs_only
    participant p11 as predecessor_run
    participant p12 as git
    participant p13 as digest
    participant p14 as frontend_reason
    participant p15 as coverage_gaps
    participant p16 as Hold
    participant p17 as lane
    participant p18 as JobPlan
    participant p19 as Command
    participant p20 as WorkflowJob
    participant p21 as saved_run
    participant p22 as documentation_path
    participant p23 as any (scripts/ci/check_plan.py:main)
    participant p24 as args.output.resolve().is_relative_to
    participant p25 as args.output.resolve
    participant p26 as Path(…).resolve (scripts/ci/check_plan.py:main)
    participant p27 as Path (scripts/ci/check_plan.py:main)
    participant p28 as ValueError (scripts/ci/check_plan.py:main)
    participant p29 as compare
    participant p30 as args.output.write_text
    p0->>p1: build
    p0->>p2: parse_args
    p0->>p3: summary
    p1->>p4: documentation_scope
    p1->>p5: _workflow_checks
    p1->>p6: aggregate_components
    p1->>p7: job_checks
    p1->>p8: execution_plan
    p4->>p9: inventory_documents
    p4->>p10: docs_only
    p4->>p11: predecessor_run
    p1->>p12: git
    p1->>p13: digest
    p1->>p14: frontend_reason
    p1->>p15: coverage_gaps
    p5->>p16: Hold
    p7->>p17: lane
    p8->>p18: JobPlan
    p8->>p19: Command
    p5->>p20: WorkflowJob
    p11->>p21: saved_run
    p10->>p22: documentation_path
    p0-->>p23: any (scripts/ci/check_plan.py:main)(...)
    p0-->>p24: args.output.resolve().is_relative_to(...)
    p0-->>p25: args.output.resolve
    p0-->>p26: Path(…).resolve (scripts/ci/check_plan.py:main)
    p0-->>p27: Path (scripts/ci/check_plan.py:main)(root)
    p0-->>p28: ValueError (scripts/ci/check_plan.py:main)('Write plans and reports outside the checkout')
    p0-->>p29: compare(args)
    p0-->>p30: args.output.write_text(...)
```

> Call sequence diagram shows 30 of 240 interactions; 210 omitted to keep the visualization within the 30-interaction and generated-diagram limits, with uncertain identities omitted rather than inferred.

> Captured boundary calls: external 4 of 84 (80 omitted); unresolved 4 of 100 (96 omitted). These counts cover the captured static trace.

Omitted captured detail, grouped by actual caller occurrence and target module:

| Caller | Parent step | Target module | Kind | Omitted interactions |
| --- | --- | --- | --- | --- |
| `scripts/ci/check_plan.py:parse_args` | 2 | - | external | 3 |
| `scripts/ci/check_plan.py:parse_args` | 2 | - | unresolved | 16 |
| `scripts/ci/check_plan.py:build` | 29 | - | unresolved | 17 |
| `scripts/ci/check_plan.py:build` | 29 | - | external | 18 |
| `scripts/ci/check_plan.py:git` | 32 | - | external | 3 |
| `scripts/ci/check_plan.py:git` | 32 | - | unresolved | 2 |
| `scripts/ci/check_plan.py:build` | 29 | [scripts/ci/check_plan.py](../modules/check_plan.md) | internal | 7 |
| `scripts/ci/check_plan.py:documentation_scope` | 45 | - | unresolved | 4 |
> Omission summary shows 8 of 42 groups; 34 further groups are not expanded here. Counts above include all omitted interactions.
> Detailed flow queries retain their own coverage and limits; omitted paths may execute at runtime.

## Data flow

<!-- Auto-generated static analysis. Treat values and boundaries as best-effort hints, not runtime proof. -->

### Analysis coverage

**Effect analysis partially available.** Flow assembly and source effect analysis are separate; empty observations do not prove an empty handler body.

Source steps: 57; effect analysis evaluated: 31, partial: 2, unavailable: 24. Counts include steps omitted from the displayed trace.

Collector observations for 33 source steps with known totals: observed: 201, emitted: 190, omitted: 11. Unavailable totals are excluded.

- Callable record unavailable for one or more source steps; those steps have no represented callable body.
- Effect collector omitted observations before flow assembly; displayed effects are partial.
- Effect collector totals unavailable; observed counts cover captured records only.

| Step | Callable record | Effect analysis | Collector totals | Observed | Emitted | Omitted |
|---|---|---|---|---:|---:|---:|
| `main` | `available` | `evaluated` | `available` | `13` | `13` | `0` |
| `parse_args` | `available` | `partial` | `available` | `12` | `10` | `2` |
| `argparse.ArgumentParser` | `not_applicable` | `not_applicable` | `not_applicable` | — | — | — |
| `__doc__.splitlines` | `not_applicable` | `not_applicable` | `not_applicable` | — | — | — |
| `parser.add_subparsers` | `not_applicable` | `not_applicable` | `not_applicable` | — | — | — |
| `commands.add_parser` | `not_applicable` | `not_applicable` | `not_applicable` | — | — | — |
| `command.add_argument` | `not_applicable` | `not_applicable` | `not_applicable` | — | — | — |
| `command.add_argument` | `not_applicable` | `not_applicable` | `not_applicable` | — | — | — |
| `command.add_argument` | `not_applicable` | `not_applicable` | `not_applicable` | — | — | — |
| `command.add_argument` | `not_applicable` | `not_applicable` | `not_applicable` | — | — | — |
| `commands.choices[…].add_argument` | `not_applicable` | `not_applicable` | `not_applicable` | — | — | — |
| `commands.choices[…].add_argument` | `not_applicable` | `not_applicable` | `not_applicable` | — | — | — |

```mermaid
flowchart LR
    s1["1. main"]
    s2["2. parse_args"]
    s3["3. argparse.ArgumentParser"]
    s4["4. __doc__.splitlines"]
    s5["5. parser.add_subparsers"]
    s6["6. commands.add_parser"]
    s7["7. command.add_argument"]
    s8["8. command.add_argument"]
    s9["9. command.add_argument"]
    s10["10. command.add_argument"]
    s11["11. commands.choices[…].add_argument"]
    s12["12. commands.choices[…].add_argument"]
    s1 -->|"parse_args(argv)"| s2
    s2 -. "argparse.ArgumentParser(description=...)" .-> s3
    s2 -. "__doc__.splitlines(data not statically known)" .-> s4
    s2 -. "parser.add_subparsers(dest='command', required=True)" .-> s5
    s2 -. "commands.add_parser(name)" .-> s6
    s2 -. "command.add_argument('--checkout', type=Path, default=ROOT, help='checkout of the tested commit')" .-> s7
    s2 -. "command.add_argument('--base', default='refs/remotes/origin/main', help='comparison ref (default: origin/main)')" .-> s8
    s2 -. "command.add_argument('--predecessor', type=Path, help='saved run of the commit before, for a push of documentation')" .-> s9
    s2 -. "command.add_argument('--output', type=Path, required=..., help='JSON file outside the checkout')" .-> s10
    s2 -. "commands.choices[…].add_argument('--candidate', help='head of the pull request when its merge is checked out')" .-> s11
    s2 -. "commands.choices[…].add_argument('--event', choices=EVENTS, default='pull_request')" .-> s12
    b0["filesystem_write args.output.write_text"]
    s1 -. "filesystem_write args.output.write_text" .-> b0
    b1["output print"]
    s1 -. "output print" .-> b1
    b2["output print"]
    s1 -. "output print" .-> b2
    click s1 "../modules/check_plan.md"
    click s2 "../modules/check_plan.md"
    classDef boundary stroke:#b45309,stroke-dasharray: 4 2
    class b0 boundary
    class b1 boundary
    class b2 boundary
```

### Step data

| Step | Inputs | Reads | Writes | Returns |
|---|---|---|---|---|
| `main` | `argv` | `ROOT`, `os`, `Hold`, `selector`, `subprocess`, `sys` | - | `compare(...)`, `0`, `2` |
| `parse_args` | `argv` | `Path`, `ROOT`, `Path`, `Path`, `EVENTS`, `Path`, `Path`, `Path` | - | `parser.parse_args(...)` |
| `argparse.ArgumentParser` | - | - | - | - |
| `__doc__.splitlines` | - | - | - | - |
| `parser.add_subparsers` | - | - | - | - |
| `commands.add_parser` | - | - | - | - |
| `command.add_argument` | - | - | - | - |
| `command.add_argument` | - | - | - | - |
| `command.add_argument` | - | - | - | - |
| `command.add_argument` | - | - | - | - |
| `commands.choices[…].add_argument` | - | - | - | - |
| `commands.choices[…].add_argument` | - | - | - | - |

### Call data

| From | To | Line | Call |
|---|---|---:|---|
| main | parse_args | 341 | `parse_args(argv)` |
| parse_args | argparse.ArgumentParser | 318 | `argparse.ArgumentParser(description=...)` |
| parse_args | __doc__.splitlines | 318 | `__doc__.splitlines(data not statically known)` |
| parse_args | parser.add_subparsers | 319 | `parser.add_subparsers(dest='command', required=True)` |
| parse_args | commands.add_parser | 321 | `commands.add_parser(name)` |
| parse_args | command.add_argument | 322 | `command.add_argument('--checkout', type=Path, default=ROOT, help='checkout of the tested commit')` |
| parse_args | command.add_argument | 323 | `command.add_argument('--base', default='refs/remotes/origin/main', help='comparison ref (default: origin/main)')` |
| parse_args | command.add_argument | 324 | `command.add_argument('--predecessor', type=Path, help='saved run of the commit before, for a push of documentation')` |
| parse_args | command.add_argument | 325 | `command.add_argument('--output', type=Path, required=..., help='JSON file outside the checkout')` |
| parse_args | commands.choices[…].add_argument | 326 | `commands.choices['plan'].add_argument('--candidate', help='head of the pull request when its merge is checked out')` |
| parse_args | commands.choices[…].add_argument | 327 | `commands.choices['plan'].add_argument('--event', choices=EVENTS, default='pull_request')` |

### Boundary effects

| Kind | Target | Step | Line |
|---|---|---|---:|
| filesystem_write | `args.output.write_text` | `main` | 349 |
| output | `print` | `main` | 350 |
| output | `print` | `main` | 354 |

### Static analysis gaps

| Kind | Step | Target | Line |
|---|---|---|---:|
| external_call | `parse_args` | `argparse.ArgumentParser` | 318 |
| external_call | `parse_args` | `__doc__.splitlines` | 318 |
| unresolved_call | `parse_args` | `parser.add_subparsers` | 319 |
| unresolved_call | `parse_args` | `commands.add_parser` | 321 |
| unresolved_call | `parse_args` | `command.add_argument` | 322 |
| unresolved_call | `parse_args` | `command.add_argument` | 323 |
| unresolved_call | `parse_args` | `command.add_argument` | 324 |
| unresolved_call | `parse_args` | `command.add_argument` | 325 |
| unresolved_call | `parse_args` | `commands.choices['plan'].add_argument` | 326 |
| unresolved_call | `parse_args` | `commands.choices['plan'].add_argument` | 327 |
| step_limit | `main` | `first 12 steps` | 0 |

## Behavior

This flow starts at `main` and is classified as `process`. The generated call and data-flow sections are bounded static projections; runtime conditions and side effects require source-level confirmation.
