# iteration_publish

**Entry point:** `main` (`process`)
**Source:** [iteration_publish](../modules/iteration_publish.md)
**Modules touched:** [iteration_ci](../modules/iteration_ci.md), [iteration_ci_jobs](../modules/iteration_ci_jobs.md), [iteration_hooks](../modules/iteration_hooks.md), [iteration_profiles](../modules/iteration_profiles.md), and 1 more

**Complete modules touched:**

- [iteration_ci](../modules/iteration_ci.md)
- [iteration_ci_jobs](../modules/iteration_ci_jobs.md)
- [iteration_hooks](../modules/iteration_hooks.md)
- [iteration_profiles](../modules/iteration_profiles.md)
- [iteration_publish](../modules/iteration_publish.md)

**Related modules:** [iteration_ci](../modules/iteration_ci.md), [iteration_hooks](../modules/iteration_hooks.md), [iteration_profiles](../modules/iteration_profiles.md), [schemas_agent](../modules/schemas_agent.md)

## Call sequence

> Static overview in presentation order, not runtime execution order. Arrows retain captured callers; representative internal continuations and boundary examples precede repeated helper detail.

<!-- Auto-generated from static call edges. Dashed arrows are external or unresolved calls. Reviewed runtime conditions and side effects belong in Behavior. -->
```mermaid
sequenceDiagram
    participant p0 as main (backend/app/cli/iteration_publish.py)
    participant p1 as build_parser (backend/app/cli/iteration_publish.py)
    participant p2 as run_hooks
    participant p3 as _check_remote
    participant p4 as GitHubCli.current_base
    participant p5 as collect_qualification
    participant p6 as coordinator_readback
    participant p7 as main (backend/app/cli/iteration_profiles.py)
    participant p8 as publish
    participant p9 as Hold
    participant p10 as _git (backend/app/cli/iteration_publish.py)
    participant p11 as GitHubCli
    participant p12 as project_ci_jobs
    participant p13 as aggregate_components
    participant p14 as write_json_atomic
    participant p15 as load_json
    participant p16 as digest
    participant p17 as _journal_lock
    participant p18 as GitHubCli._run
    participant p19 as build_parser (backend/app/cli/iteration_profiles.py)
    participant p20 as _coordinator_readback
    participant p21 as doctor
    participant p22 as _publish
    participant p23 as load_profiles
    participant p24 as _strings
    participant p25 as _git (backend/app/cli/iteration_hooks.py)
    participant p26 as _bounded
    participant p27 as _target
    participant p28 as verify_qualification
    participant p29 as any (backend/app/cli/iteration_publish.py:main)
    participant p30 as build_parser().parse_args (backend/app/cli/iteration_publish.py:main)
    p0->>p1: build_parser (backend/app/cli/iteration_publish.py)
    p0->>p2: run_hooks
    p0->>p3: _check_remote
    p0->>p4: GitHubCli.current_base
    p0->>p5: collect_qualification
    p0->>p6: coordinator_readback
    p0->>p7: main (backend/app/cli/iteration_profiles.py)
    p0->>p8: publish
    p0->>p9: Hold
    p0->>p10: _git (backend/app/cli/iteration_publish.py)
    p0->>p11: GitHubCli
    p0->>p12: project_ci_jobs
    p0->>p13: aggregate_components
    p0->>p14: write_json_atomic
    p0->>p15: load_json
    p0->>p16: digest
    p6->>p17: _journal_lock
    p4->>p18: GitHubCli._run
    p7->>p19: build_parser (backend/app/cli/iteration_profiles.py)
    p6->>p20: _coordinator_readback
    p7->>p21: doctor
    p8->>p22: _publish
    p2->>p23: load_profiles
    p2->>p24: _strings
    p2->>p25: _git (backend/app/cli/iteration_hooks.py)
    p2->>p26: _bounded
    p2->>p27: _target
    p2->>p28: verify_qualification
    p0-->>p29: any (backend/app/cli/iteration_publish.py:main)(target)
    p0-->>p30: build_parser().parse_args (backend/app/cli/iteration_publish.py:main)(argv)
```

> Call sequence diagram shows 30 of 1203 interactions; 1173 omitted to keep the visualization within the 30-interaction and generated-diagram limits, with uncertain identities omitted rather than inferred.

> Captured boundary calls: external 1 of 382 (381 omitted); unresolved 1 of 491 (490 omitted). These counts cover the captured static trace.

Omitted captured detail, grouped by actual caller occurrence and target module:

| Caller | Parent step | Target module | Kind | Omitted interactions |
| --- | --- | --- | --- | --- |
| `backend/app/cli/iteration_publish.py:build_parser` | 3 | - | external | 4 |
| `backend/app/cli/iteration_publish.py:build_parser` | 3 | - | unresolved | 25 |
| `backend/app/cli/iteration_publish.py:build_parser` | 3 | [backend/app/cli/iteration_hooks.py](../modules/iteration_hooks.md) | internal | 1 |
| `backend/app/cli/iteration_hooks.py:add_hook_arguments` | 16 | - | unresolved | 7 |
| `backend/app/cli/iteration_hooks.py:add_hook_arguments` | 16 | - | external | 1 |
| `backend/app/cli/iteration_publish.py:build_parser` | 3 | [backend/app/cli/iteration_profiles.py](../modules/iteration_profiles.md) | internal | 1 |
| `backend/app/cli/iteration_profiles.py:add_doctor_arguments` | 42 | - | unresolved | 5 |
| `backend/app/cli/iteration_profiles.py:add_doctor_arguments` | 42 | - | external | 1 |
> Omission summary shows 8 of 178 groups; 170 further groups are not expanded here. Counts above include all omitted interactions.
> Detailed flow queries retain their own coverage and limits; omitted paths may execute at runtime.

## Data flow

<!-- Auto-generated static analysis. Treat values and boundaries as best-effort hints, not runtime proof. -->

### Analysis coverage

**Effect analysis partially available.** Flow assembly and source effect analysis are separate; empty observations do not prove an empty handler body.

Source steps: 331; effect analysis evaluated: 176, partial: 5, unavailable: 150. Counts include steps omitted from the displayed trace.

Collector observations for 181 source steps with known totals: observed: 889, emitted: 863, omitted: 26. Unavailable totals are excluded.

- Callable record unavailable for one or more source steps; those steps have no represented callable body.
- Effect collector omitted observations before flow assembly; displayed effects are partial.
- Effect collector totals unavailable; observed counts cover captured records only.

| Step | Callable record | Effect analysis | Collector totals | Observed | Emitted | Omitted |
|---|---|---|---|---:|---:|---:|
| `main (backend/app/cli/iteration_publish.py)` | `available` | `partial` | `available` | `27` | `26` | `1` |
| `build_parser().parse_args (backend/app/cli/iteration_publish.py:main)` | `not_applicable` | `not_applicable` | `not_applicable` | — | — | — |
| `build_parser (backend/app/cli/iteration_publish.py)` | `available` | `partial` | `available` | `10` | `9` | `1` |
| `argparse.ArgumentParser (backend/app/cli/iteration_publish.py:build_parser)` | `not_applicable` | `not_applicable` | `not_applicable` | — | — | — |
| `parser.add_subparsers (backend/app/cli/iteration_publish.py:build_parser)` | `not_applicable` | `not_applicable` | `not_applicable` | — | — | — |
| `commands.add_parser (backend/app/cli/iteration_publish.py:build_parser)` | `not_applicable` | `not_applicable` | `not_applicable` | — | — | — |
| `command.add_argument (backend/app/cli/iteration_publish.py:build_parser)` | `not_applicable` | `not_applicable` | `not_applicable` | — | — | — |
| `Path.cwd (backend/app/cli/iteration_publish.py:build_parser)` | `not_applicable` | `not_applicable` | `not_applicable` | — | — | — |
| `command.add_argument (backend/app/cli/iteration_publish.py:build_parser)` | `not_applicable` | `not_applicable` | `not_applicable` | — | — | — |
| `command.add_argument (backend/app/cli/iteration_publish.py:build_parser)` | `not_applicable` | `not_applicable` | `not_applicable` | — | — | — |
| `command.add_argument (backend/app/cli/iteration_publish.py:build_parser)` | `not_applicable` | `not_applicable` | `not_applicable` | — | — | — |
| `command.add_argument (backend/app/cli/iteration_publish.py:build_parser)` | `not_applicable` | `not_applicable` | `not_applicable` | — | — | — |

```mermaid
flowchart LR
    s1["1. main (backend/app/cli/iteration_publish.py)"]
    s2["2. build_parser().parse_args (backend/app/cli/iteration_publish.py:main)"]
    s3["3. build_parser (backend/app/cli/iteration_publish.py)"]
    s4["4. argparse.ArgumentParser (backend/app/cli/iteration_publish.py:build_parser)"]
    s5["5. parser.add_subparsers (backend/app/cli/iteration_publish.py:build_parser)"]
    s6["6. commands.add_parser (backend/app/cli/iteration_publish.py:build_parser)"]
    s7["7. command.add_argument (backend/app/cli/iteration_publish.py:build_parser)"]
    s8["8. Path.cwd (backend/app/cli/iteration_publish.py:build_parser)"]
    s9["9. command.add_argument (backend/app/cli/iteration_publish.py:build_parser)"]
    s10["10. command.add_argument (backend/app/cli/iteration_publish.py:build_parser)"]
    s11["11. command.add_argument (backend/app/cli/iteration_publish.py:build_parser)"]
    s12["12. command.add_argument (backend/app/cli/iteration_publish.py:build_parser)"]
    s1 -. "build_parser().parse_args (backend/app/cli/iteration_publish.py:main)(argv)" .-> s2
    s1 -->|"build_parser (backend/app/cli/iteration_publish.py)(data not statically known)"| s3
    s3 -. "argparse.ArgumentParser (backend/app/cli/iteration_publish.py:build_parser)(description=__doc__)" .-> s4
    s3 -. "parser.add_subparsers (backend/app/cli/iteration_publish.py:build_parser)(dest='command', required=True)" .-> s5
    s3 -. "commands.add_parser (backend/app/cli/iteration_publish.py:build_parser)(name, help='Prepare or reconcile one exact candidate')" .-> s6
    s3 -. "command.add_argument (backend/app/cli/iteration_publish.py:build_parser)('--repository-root', type=Path, default=Path.cwd(...))" .-> s7
    s3 -. "Path.cwd (backend/app/cli/iteration_publish.py:build_parser)(data not statically known)" .-> s8
    s3 -. "command.add_argument (backend/app/cli/iteration_publish.py:build_parser)('--authorization', type=Path, required=True)" .-> s9
    s3 -. "command.add_argument (backend/app/cli/iteration_publish.py:build_parser)('--ci-receipt', type=Path, required=True)" .-> s10
    s3 -. "command.add_argument (backend/app/cli/iteration_publish.py:build_parser)('--submission', type=Path, required=True)" .-> s11
    s3 -. "command.add_argument (backend/app/cli/iteration_publish.py:build_parser)('--journal', type=Path, required=True)" .-> s12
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
| `main (backend/app/cli/iteration_publish.py)` | `argv: list[str] \| None`, `doctor_http_get` | `httpx`, `sqlite3`, `subprocess`, `sys`, `Hold`, `sys`, `httpx`, `sys` | - | `run_hooks(...)`, `0`, `0`, `coordinator_readback(...)`, `profiles_main(...)`, `publish(...)`, `2`, `2` |
| `build_parser().parse_args (backend/app/cli/iteration_publish.py:main)` | - | - | - | - |
| `build_parser (backend/app/cli/iteration_publish.py)` | - | `Path`, `Path`, `Path`, `Path`, `Path`, `Path`, `Path`, `Path` | - | `parser` |
| `argparse.ArgumentParser (backend/app/cli/iteration_publish.py:build_parser)` | - | - | - | - |
| `parser.add_subparsers (backend/app/cli/iteration_publish.py:build_parser)` | - | - | - | - |
| `commands.add_parser (backend/app/cli/iteration_publish.py:build_parser)` | - | - | - | - |
| `command.add_argument (backend/app/cli/iteration_publish.py:build_parser)` | - | - | - | - |
| `Path.cwd (backend/app/cli/iteration_publish.py:build_parser)` | - | - | - | - |
| `command.add_argument (backend/app/cli/iteration_publish.py:build_parser)` | - | - | - | - |
| `command.add_argument (backend/app/cli/iteration_publish.py:build_parser)` | - | - | - | - |
| `command.add_argument (backend/app/cli/iteration_publish.py:build_parser)` | - | - | - | - |
| `command.add_argument (backend/app/cli/iteration_publish.py:build_parser)` | - | - | - | - |

### Call data

| From | To | Line | Call |
|---|---|---:|---|
| main (backend/app/cli/iteration_publish.py) | build_parser().parse_args (backend/app/cli/iteration_publish.py:main) | 667 | `build_parser().parse_args(argv)` |
| main (backend/app/cli/iteration_publish.py) | build_parser (backend/app/cli/iteration_publish.py) | 667 | `build_parser(data not statically known)` |
| build_parser (backend/app/cli/iteration_publish.py) | argparse.ArgumentParser (backend/app/cli/iteration_publish.py:build_parser) | 632 | `argparse.ArgumentParser(description=__doc__)` |
| build_parser (backend/app/cli/iteration_publish.py) | parser.add_subparsers (backend/app/cli/iteration_publish.py:build_parser) | 633 | `parser.add_subparsers(dest='command', required=True)` |
| build_parser (backend/app/cli/iteration_publish.py) | commands.add_parser (backend/app/cli/iteration_publish.py:build_parser) | 635 | `commands.add_parser(name, help='Prepare or reconcile one exact candidate')` |
| build_parser (backend/app/cli/iteration_publish.py) | command.add_argument (backend/app/cli/iteration_publish.py:build_parser) | 636 | `command.add_argument('--repository-root', type=Path, default=Path.cwd(...))` |
| build_parser (backend/app/cli/iteration_publish.py) | Path.cwd (backend/app/cli/iteration_publish.py:build_parser) | 636 | `Path.cwd(data not statically known)` |
| build_parser (backend/app/cli/iteration_publish.py) | command.add_argument (backend/app/cli/iteration_publish.py:build_parser) | 637 | `command.add_argument('--authorization', type=Path, required=True)` |
| build_parser (backend/app/cli/iteration_publish.py) | command.add_argument (backend/app/cli/iteration_publish.py:build_parser) | 638 | `command.add_argument('--ci-receipt', type=Path, required=True)` |
| build_parser (backend/app/cli/iteration_publish.py) | command.add_argument (backend/app/cli/iteration_publish.py:build_parser) | 639 | `command.add_argument('--submission', type=Path, required=True)` |
| build_parser (backend/app/cli/iteration_publish.py) | command.add_argument (backend/app/cli/iteration_publish.py:build_parser) | 640 | `command.add_argument('--journal', type=Path, required=True)` |

### Boundary effects

| Kind | Target | Step | Line |
|---|---|---|---:|
| output | `print` | `main` | 686 |
| output | `print` | `main` | 701 |
| mutation | `doctor_args.extend` | `main` | 708 |
| mutation | `doctor_args.extend` | `main` | 710 |
| mutation | `doctor_args.append` | `main` | 712 |
| output | `print` | `main` | 716 |
| output | `print` | `main` | 719 |
| output | `print` | `main` | 722 |

### Static analysis gaps

| Kind | Step | Target | Line |
|---|---|---|---:|
| unresolved_call | `main` | `build_parser().parse_args` | 667 |
| external_call | `build_parser` | `argparse.ArgumentParser` | 632 |
| unresolved_call | `build_parser` | `parser.add_subparsers` | 633 |
| unresolved_call | `build_parser` | `commands.add_parser` | 635 |
| unresolved_call | `build_parser` | `command.add_argument` | 636 |
| external_call | `build_parser` | `Path.cwd` | 636 |
| unresolved_call | `build_parser` | `command.add_argument` | 637 |
| unresolved_call | `build_parser` | `command.add_argument` | 638 |
| unresolved_call | `build_parser` | `command.add_argument` | 639 |
| unresolved_call | `build_parser` | `command.add_argument` | 640 |
| step_limit | `main` | `first 12 steps` | 0 |

## Behavior

The local publish command binds an authorized repository, target branch, candidate commit and CI qualification to a durable journal before the GitHub write. On restart it reconciles the recorded candidate and reuses the worker submission key. The worker records criterion evidence and links under its assignment fence. A coordinator using a separate credential can then read the current canonical task and its evidence.

`workchord-iteration doctor` delegates to the profile doctor and returns its exit status before entering the publication workflow. It forwards the checkout location, any supplied instance and host profiles, the output format, and the optional model probe setting.

When `ci-contract` receives any target option, it requires the repository, branch, and remote together. Before selecting jobs, it checks that the remote matches the repository, the checkout is clean at the supplied head, and GitHub reports the supplied base as the current tip of the target branch. A moved target puts qualification on hold.
