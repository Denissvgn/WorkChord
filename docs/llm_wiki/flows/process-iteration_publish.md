# iteration_publish

**Entry point:** `main` (`process`)
**Source:** [iteration_publish](../modules/iteration_publish.md)
**Modules touched:** [agent_service](../modules/agent_service.md), [iteration_ci](../modules/iteration_ci.md), [iteration_ci_jobs](../modules/iteration_ci_jobs.md), [iteration_hooks](../modules/iteration_hooks.md), and 4 more

**Complete modules touched:**

- [agent_service](../modules/agent_service.md)
- [iteration_ci](../modules/iteration_ci.md)
- [iteration_ci_jobs](../modules/iteration_ci_jobs.md)
- [iteration_hooks](../modules/iteration_hooks.md)
- [iteration_profiles](../modules/iteration_profiles.md)
- [iteration_publish](../modules/iteration_publish.md)
- [iteration_supervisor](../modules/iteration_supervisor.md)
- [schemas_agent](../modules/schemas_agent.md)

**Related modules:** [agent_service](../modules/agent_service.md), [iteration_ci](../modules/iteration_ci.md), [iteration_hooks](../modules/iteration_hooks.md), [iteration_profiles](../modules/iteration_profiles.md), and 1 more

**Complete related modules:**

- [agent_service](../modules/agent_service.md)
- [iteration_ci](../modules/iteration_ci.md)
- [iteration_hooks](../modules/iteration_hooks.md)
- [iteration_profiles](../modules/iteration_profiles.md)
- [schemas_agent](../modules/schemas_agent.md)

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
    participant p8 as status
    participant p9 as execute
    participant p10 as publish
    participant p11 as Hold
    participant p12 as _git (backend/app/cli/iteration_publish.py)
    participant p13 as GitHubCli
    participant p14 as project_ci_jobs
    participant p15 as aggregate_components
    participant p16 as write_json_atomic
    participant p17 as load_json
    participant p18 as digest
    participant p19 as _journal_lock
    participant p20 as GitHubCli._run
    participant p21 as build_parser (backend/app/cli/iteration_profiles.py)
    participant p22 as add_arguments
    participant p23 as _coordinator_readback
    participant p24 as doctor
    participant p25 as _publish
    participant p26 as load_profiles
    participant p27 as _live_step
    participant p28 as _status
    participant p29 as any (backend/app/cli/iteration_publish.py:main)
    participant p30 as build_parser().parse_args (backend/app/cli/iteration_publish.py:main)
    p0->>p1: build_parser (backend/app/cli/iteration_publish.py)
    p0->>p2: run_hooks
    p0->>p3: _check_remote
    p0->>p4: GitHubCli.current_base
    p0->>p5: collect_qualification
    p0->>p6: coordinator_readback
    p0->>p7: main (backend/app/cli/iteration_profiles.py)
    p0->>p8: status
    p0->>p9: execute
    p0->>p10: publish
    p0->>p11: Hold
    p0->>p12: _git (backend/app/cli/iteration_publish.py)
    p0->>p13: GitHubCli
    p0->>p14: project_ci_jobs
    p0->>p15: aggregate_components
    p0->>p16: write_json_atomic
    p0->>p17: load_json
    p0->>p18: digest
    p6->>p19: _journal_lock
    p4->>p20: GitHubCli._run
    p7->>p21: build_parser (backend/app/cli/iteration_profiles.py)
    p1->>p22: add_arguments
    p6->>p23: _coordinator_readback
    p7->>p24: doctor
    p10->>p25: _publish
    p2->>p26: load_profiles
    p8->>p27: _live_step
    p8->>p28: _status
    p0-->>p29: any (backend/app/cli/iteration_publish.py:main)(target)
    p0-->>p30: build_parser().parse_args (backend/app/cli/iteration_publish.py:main)(argv)
```

> Call sequence diagram shows 30 of 1733 interactions; 1703 omitted to keep the visualization within the 30-interaction and generated-diagram limits, with uncertain identities omitted rather than inferred.

> Captured boundary calls: external 1 of 464 (463 omitted); unresolved 1 of 699 (698 omitted). These counts cover the captured static trace.

Omitted captured detail, grouped by actual caller occurrence and target module:

| Caller | Parent step | Target module | Kind | Omitted interactions |
| --- | --- | --- | --- | --- |
| `backend/app/cli/iteration_publish.py:build_parser` | 3 | - | external | 3 |
| `backend/app/cli/iteration_publish.py:build_parser` | 3 | - | unresolved | 18 |
| `backend/app/cli/iteration_supervisor.py:add_arguments` | 6 | - | unresolved | 8 |
| `backend/app/cli/iteration_supervisor.py:add_arguments` | 6 | [backend/app/cli/iteration_publish.py](../modules/iteration_publish.md) | internal | 1 |
| `backend/app/cli/iteration_publish.py:_add_publication_arguments` | 8 | - | unresolved | 7 |
| `backend/app/cli/iteration_publish.py:_add_publication_arguments` | 8 | - | external | 1 |
| `backend/app/cli/iteration_supervisor.py:add_arguments` | 6 | - | external | 1 |
| `backend/app/cli/iteration_publish.py:build_parser` | 3 | [backend/app/cli/iteration_publish.py](../modules/iteration_publish.md) | internal | 1 |
> Omission summary shows 8 of 311 groups; 303 further groups are not expanded here. Counts above include all omitted interactions.
> Detailed flow queries retain their own coverage and limits; omitted paths may execute at runtime.

> Trace truncated at the depth limit; deeper calls are omitted.

## Data flow

<!-- Auto-generated static analysis. Treat values and boundaries as best-effort hints, not runtime proof. -->

### Analysis coverage

**Effect analysis partially available.** Flow assembly and source effect analysis are separate; empty observations do not prove an empty handler body.

Source steps: 571; effect analysis evaluated: 317, partial: 8, unavailable: 246. Counts include steps omitted from the displayed trace.

Collector observations for 325 source steps with known totals: observed: 1707, emitted: 1667, omitted: 40. Unavailable totals are excluded.

- Callable record unavailable for one or more source steps; those steps have no represented callable body.
- Effect collector omitted observations before flow assembly; displayed effects are partial.
- Effect collector totals unavailable; observed counts cover captured records only.

| Step | Callable record | Effect analysis | Collector totals | Observed | Emitted | Omitted |
|---|---|---|---|---:|---:|---:|
| `main (backend/app/cli/iteration_publish.py)` | `available` | `partial` | `available` | `30` | `26` | `4` |
| `build_parser().parse_args (backend/app/cli/iteration_publish.py:main)` | `not_applicable` | `not_applicable` | `not_applicable` | — | — | — |
| `build_parser (backend/app/cli/iteration_publish.py)` | `available` | `evaluated` | `available` | `5` | `5` | `0` |
| `argparse.ArgumentParser (backend/app/cli/iteration_publish.py:build_parser)` | `not_applicable` | `not_applicable` | `not_applicable` | — | — | — |
| `parser.add_subparsers (backend/app/cli/iteration_publish.py:build_parser)` | `not_applicable` | `not_applicable` | `not_applicable` | — | — | — |
| `add_arguments` | `available` | `evaluated` | `available` | `3` | `3` | `0` |
| `commands.add_parser (backend/app/cli/iteration…pervisor.py:add_arguments)` | `not_applicable` | `not_applicable` | `not_applicable` | — | — | — |
| `_add_publication_arguments` | `available` | `evaluated` | `available` | `7` | `7` | `0` |
| `command.add_argument (backend/app/cli/iteration…add_publication_arguments)` | `not_applicable` | `not_applicable` | `not_applicable` | — | — | — |
| `Path.cwd (backend/app/cli/iteration…add_publication_arguments)` | `not_applicable` | `not_applicable` | `not_applicable` | — | — | — |
| `command.add_argument (backend/app/cli/iteration…add_publication_arguments)` | `not_applicable` | `not_applicable` | `not_applicable` | — | — | — |
| `command.add_argument (backend/app/cli/iteration…add_publication_arguments)` | `not_applicable` | `not_applicable` | `not_applicable` | — | — | — |

```mermaid
flowchart LR
    s1["1. main (backend/app/cli/iteration_publish.py)"]
    s2["2. build_parser().parse_args (backend/app/cli/iteration_publish.py:main)"]
    s3["3. build_parser (backend/app/cli/iteration_publish.py)"]
    s4["4. argparse.ArgumentParser (backend/app/cli/iteration_publish.py:build_parser)"]
    s5["5. parser.add_subparsers (backend/app/cli/iteration_publish.py:build_parser)"]
    s6["6. add_arguments"]
    s7["7. commands.add_parser (backend/app/cli/iteration…pervisor.py:add_arguments)"]
    s8["8. _add_publication_arguments"]
    s9["9. command.add_argument (backend/app/cli/iteration…add_publication_arguments)"]
    s10["10. Path.cwd (backend/app/cli/iteration…add_publication_arguments)"]
    s11["11. command.add_argument (backend/app/cli/iteration…add_publication_arguments)"]
    s12["12. command.add_argument (backend/app/cli/iteration…add_publication_arguments)"]
    s1 -. "build_parser().parse_args (backend/app/cli/iteration_publish.py:main)(argv)" .-> s2
    s1 -->|"build_parser (backend/app/cli/iteration_publish.py)(data not statically known)"| s3
    s3 -. "argparse.ArgumentParser (backend/app/cli/iteration_publish.py:build_parser)(description=__doc__)" .-> s4
    s3 -. "parser.add_subparsers (backend/app/cli/iteration_publish.py:build_parser)(dest='command', required=True)" .-> s5
    s3 -->|"add_arguments(commands)"| s6
    s6 -. "commands.add_parser (backend/app/cli/iteration…pervisor.py:add_arguments)('run', help='Journal and run one qualified, scoped candidate')" .-> s7
    s6 -->|"_add_publication_arguments(run)"| s8
    s8 -. "command.add_argument (backend/app/cli/iteration…add_publication_arguments)('--repository-root', type=Path, default=Path.cwd(...))" .-> s9
    s8 -. "Path.cwd (backend/app/cli/iteration…add_publication_arguments)(data not statically known)" .-> s10
    s8 -. "command.add_argument (backend/app/cli/iteration…add_publication_arguments)('--authorization', type=Path, required=required)" .-> s11
    s8 -. "command.add_argument (backend/app/cli/iteration…add_publication_arguments)('--ci-receipt', type=Path, required=required)" .-> s12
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
    click s6 "../modules/iteration_supervisor.md"
    click s8 "../modules/iteration_publish.md"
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
| `main (backend/app/cli/iteration_publish.py)` | `argv: list[str] \| None`, `doctor_http_get` | `httpx`, `sqlite3`, `subprocess`, `sys`, `Hold`, `sys`, `httpx`, `sys` | - | `run_hooks(...)`, `0`, `0`, `coordinator_readback(...)`, `profiles_main(...)`, `iteration_supervisor.status(...)`, `iteration_supervisor.execute(...)`, `iteration_supervisor.execute(...)` |
| `build_parser().parse_args (backend/app/cli/iteration_publish.py:main)` | - | - | - | - |
| `build_parser (backend/app/cli/iteration_publish.py)` | - | `Path`, `Path`, `Path`, `Path` | - | `parser` |
| `argparse.ArgumentParser (backend/app/cli/iteration_publish.py:build_parser)` | - | - | - | - |
| `parser.add_subparsers (backend/app/cli/iteration_publish.py:build_parser)` | - | - | - | - |
| `add_arguments` | `commands` | `Path`, `Path` | - | - |
| `commands.add_parser (backend/app/cli/iteration…pervisor.py:add_arguments)` | - | - | - | - |
| `_add_publication_arguments` | `command`, `required` | `Path`, `Path`, `Path`, `Path`, `Path` | - | - |
| `command.add_argument (backend/app/cli/iteration…add_publication_arguments)` | - | - | - | - |
| `Path.cwd (backend/app/cli/iteration…add_publication_arguments)` | - | - | - | - |
| `command.add_argument (backend/app/cli/iteration…add_publication_arguments)` | - | - | - | - |
| `command.add_argument (backend/app/cli/iteration…add_publication_arguments)` | - | - | - | - |

### Call data

| From | To | Line | Call |
|---|---|---:|---|
| main (backend/app/cli/iteration_publish.py) | build_parser().parse_args (backend/app/cli/iteration_publish.py:main) | 859 | `build_parser().parse_args(argv)` |
| main (backend/app/cli/iteration_publish.py) | build_parser (backend/app/cli/iteration_publish.py) | 859 | `build_parser(data not statically known)` |
| build_parser (backend/app/cli/iteration_publish.py) | argparse.ArgumentParser (backend/app/cli/iteration_publish.py:build_parser) | 825 | `argparse.ArgumentParser(description=__doc__)` |
| build_parser (backend/app/cli/iteration_publish.py) | parser.add_subparsers (backend/app/cli/iteration_publish.py:build_parser) | 826 | `parser.add_subparsers(dest='command', required=True)` |
| build_parser (backend/app/cli/iteration_publish.py) | add_arguments | 827 | `iteration_supervisor.add_arguments(commands)` |
| add_arguments | commands.add_parser (backend/app/cli/iteration…pervisor.py:add_arguments) | 1253 | `commands.add_parser('run', help='Journal and run one qualified, scoped candidate')` |
| add_arguments | _add_publication_arguments | 1254 | `publication._add_publication_arguments(run)` |
| _add_publication_arguments | command.add_argument (backend/app/cli/iteration…add_publication_arguments) | 813 | `command.add_argument('--repository-root', type=Path, default=Path.cwd(...))` |
| _add_publication_arguments | Path.cwd (backend/app/cli/iteration…add_publication_arguments) | 813 | `Path.cwd(data not statically known)` |
| _add_publication_arguments | command.add_argument (backend/app/cli/iteration…add_publication_arguments) | 814 | `command.add_argument('--authorization', type=Path, required=required)` |
| _add_publication_arguments | command.add_argument (backend/app/cli/iteration…add_publication_arguments) | 815 | `command.add_argument('--ci-receipt', type=Path, required=required)` |

### Boundary effects

| Kind | Target | Step | Line |
|---|---|---|---:|
| output | `print` | `main` | 878 |
| output | `print` | `main` | 893 |
| mutation | `doctor_args.extend` | `main` | 900 |
| mutation | `doctor_args.extend` | `main` | 902 |
| mutation | `doctor_args.append` | `main` | 904 |
| output | `print` | `main` | 919 |
| output | `print` | `main` | 922 |
| output | `print` | `main` | 925 |

### Static analysis gaps

| Kind | Step | Target | Line |
|---|---|---|---:|
| unresolved_call | `main` | `build_parser().parse_args` | 859 |
| external_call | `build_parser` | `argparse.ArgumentParser` | 825 |
| unresolved_call | `build_parser` | `parser.add_subparsers` | 826 |
| unresolved_call | `add_arguments` | `commands.add_parser` | 1253 |
| unresolved_call | `_add_publication_arguments` | `command.add_argument` | 813 |
| external_call | `_add_publication_arguments` | `Path.cwd` | 813 |
| unresolved_call | `_add_publication_arguments` | `command.add_argument` | 814 |
| unresolved_call | `_add_publication_arguments` | `command.add_argument` | 815 |
| step_limit | `main` | `first 12 steps` | 0 |
| truncated_flow | `main` | `depth limit` | 0 |

## Behavior

The local publish command binds an authorized repository, target branch, candidate commit and CI qualification to a durable journal before the GitHub write. On restart it reconciles the recorded candidate and reuses the worker submission key. The worker records criterion evidence and links under its assignment fence. A coordinator using a separate credential can then read the current canonical task and its evidence.

`workchord-iteration doctor` delegates to the profile doctor and returns its exit status before entering the publication workflow. It forwards the checkout location, any supplied instance and host profiles, the output format, and the optional model probe setting.

When `ci-contract` receives any target option, it requires the repository, branch, and remote together. Before selecting jobs, it checks that the remote matches the repository, the checkout is clean at the supplied head, and GitHub reports the supplied base as the current tip of the target branch. A moved target puts qualification on hold.

`workchord-iteration run` creates a supervisor journal. Supervisor `resume` uses the saved journal, while legacy publication resume uses the original publication inputs. `status` reports the next owner, action, and any blocker. Live status adds read-only GitHub and WorkChord checks according to the recorded stage.

Supervisor `status` reports the highest task version available from the worker fence, submission and renewal evidence, and coordinator readback. Live status can include a newer observation without writing it to the journal.
