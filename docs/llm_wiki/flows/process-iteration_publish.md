# iteration_publish

**Entry point:** `main` (`process`)
**Source:** [iteration_publish](../modules/iteration_publish.md)
**Modules touched:** [agent_service](../modules/agent_service.md), [github_status_service](../modules/github_status_service.md), [iteration_ci](../modules/iteration_ci.md), [iteration_ci_jobs](../modules/iteration_ci_jobs.md), and 14 more

**Complete modules touched:**

- [agent_service](../modules/agent_service.md)
- [github_status_service](../modules/github_status_service.md)
- [iteration_ci](../modules/iteration_ci.md)
- [iteration_ci_jobs](../modules/iteration_ci_jobs.md)
- [iteration_coordinator](../modules/iteration_coordinator.md)
- [iteration_dispatch](../modules/iteration_dispatch.md)
- [iteration_hooks](../modules/iteration_hooks.md)
- [iteration_limits](../modules/iteration_limits.md)
- [iteration_profiles](../modules/iteration_profiles.md)
- [iteration_publish](../modules/iteration_publish.md)
- [iteration_release](../modules/iteration_release.md)
- [iteration_review](../modules/iteration_review.md)
- [iteration_supervisor](../modules/iteration_supervisor.md)
- [iteration_watch](../modules/iteration_watch.md)
- [schemas_agent](../modules/schemas_agent.md)
- [services_work_metrics](../modules/services_work_metrics.md)
- [subscription_sources](../modules/subscription_sources.md)
- [time](../modules/time.md)

**Related modules:** [agent_service](../modules/agent_service.md), [iteration_ci](../modules/iteration_ci.md), [iteration_coordinator](../modules/iteration_coordinator.md), [iteration_dispatch](../modules/iteration_dispatch.md), and 7 more

**Complete related modules:**

- [agent_service](../modules/agent_service.md)
- [iteration_ci](../modules/iteration_ci.md)
- [iteration_coordinator](../modules/iteration_coordinator.md)
- [iteration_dispatch](../modules/iteration_dispatch.md)
- [iteration_hooks](../modules/iteration_hooks.md)
- [iteration_limits](../modules/iteration_limits.md)
- [iteration_profiles](../modules/iteration_profiles.md)
- [iteration_review](../modules/iteration_review.md)
- [iteration_throttle](../modules/iteration_throttle.md)
- [schemas_agent](../modules/schemas_agent.md)
- [subscription_sources](../modules/subscription_sources.md)

## Call sequence

> Static overview in presentation order, not runtime execution order. Arrows retain captured callers; representative internal continuations and boundary examples precede repeated helper detail.

<!-- Auto-generated from static call edges. Dashed arrows are external or unresolved calls. Reviewed runtime conditions and side effects belong in Behavior. -->
```mermaid
sequenceDiagram
    participant p0 as main (backend/app/cli/iteration_publish.py)
    participant p1 as build_parser (backend/app/cli/iteration_publish.py)
    participant p2 as coordinate
    participant p3 as capture
    participant p4 as quota_check
    participant p5 as dispatch
    participant p6 as run_hooks
    participant p7 as GitHubCli.current_base
    participant p8 as collect_qualification
    participant p9 as coordinator_readback
    participant p10 as renew_verification
    participant p11 as review_status
    participant p12 as review
    participant p13 as main (backend/app/cli/iteration_profiles.py)
    participant p14 as status
    participant p15 as execute
    participant p16 as publish
    participant p17 as Hold
    participant p18 as _check_remote
    participant p19 as _git (backend/app/cli/iteration_publish.py)
    participant p20 as GitHubCli
    participant p21 as project_ci_jobs
    participant p22 as aggregate_components
    participant p23 as write_json_atomic
    participant p24 as load_json
    participant p25 as digest
    participant p26 as host
    participant p27 as GitHubCli._run
    participant p28 as _candidate (backend/app/cli/iteration_review.py)
    participant p29 as getattr (backend/app/cli/iteration_publish.py:main)
    participant p30 as build_parser().parse_args (backend/app/cli/iteration_publish.py:main)
    p0->>p1: build_parser (backend/app/cli/iteration_publish.py)
    p0->>p2: coordinate
    p0->>p3: capture
    p0->>p4: quota_check
    p0->>p5: dispatch
    p0->>p6: run_hooks
    p0->>p7: GitHubCli.current_base
    p0->>p8: collect_qualification
    p0->>p9: coordinator_readback
    p0->>p10: renew_verification
    p0->>p11: review_status
    p0->>p12: review
    p0->>p13: main (backend/app/cli/iteration_profiles.py)
    p0->>p14: status
    p0->>p15: execute
    p0->>p16: publish
    p0->>p17: Hold
    p0->>p18: _check_remote
    p0->>p19: _git (backend/app/cli/iteration_publish.py)
    p0->>p20: GitHubCli
    p0->>p21: project_ci_jobs
    p0->>p22: aggregate_components
    p0->>p23: write_json_atomic
    p0->>p24: load_json
    p0->>p25: digest
    p2->>p26: host
    p7->>p27: GitHubCli._run
    p10->>p28: _candidate (backend/app/cli/iteration_review.py)
    p0-->>p29: getattr (backend/app/cli/iteration_publish.py:main)(iteration_watch, args.command.replace(...))
    p0-->>p30: build_parser().parse_args (backend/app/cli/iteration_publish.py:main)(argv)
```

> Call sequence diagram shows 30 of 3234 interactions; 3204 omitted to keep the visualization within the 30-interaction and generated-diagram limits, with uncertain identities omitted rather than inferred.

> Captured boundary calls: external 1 of 756 (755 omitted); unresolved 1 of 1349 (1348 omitted). These counts cover the captured static trace.

Omitted captured detail, grouped by actual caller occurrence and target module:

| Caller | Parent step | Target module | Kind | Omitted interactions |
| --- | --- | --- | --- | --- |
| `backend/app/cli/iteration_publish.py:build_parser` | 3 | - | external | 3 |
| `backend/app/cli/iteration_publish.py:build_parser` | 3 | - | unresolved | 30 |
| `backend/app/cli/iteration_publish.py:build_parser` | 3 | [backend/app/cli/iteration_coordinator.py](../modules/iteration_coordinator.md) | internal | 1 |
| `backend/app/cli/iteration_coordinator.py:add_arguments` | 6 | - | unresolved | 6 |
| `backend/app/cli/iteration_publish.py:build_parser` | 3 | [backend/app/cli/iteration_dispatch.py](../modules/iteration_dispatch.md) | internal | 1 |
| `backend/app/cli/iteration_dispatch.py:add_arguments` | 13 | - | unresolved | 6 |
| `backend/app/cli/iteration_dispatch.py:add_arguments` | 13 | - | external | 1 |
| `backend/app/cli/iteration_publish.py:build_parser` | 3 | [backend/app/cli/iteration_release.py](../modules/iteration_release.md) | internal | 1 |
> Omission summary shows 8 of 616 groups; 608 further groups are not expanded here. Counts above include all omitted interactions.
> Detailed flow queries retain their own coverage and limits; omitted paths may execute at runtime.

> Trace truncated at the depth limit; deeper calls are omitted.

## Data flow

<!-- Auto-generated static analysis. Treat values and boundaries as best-effort hints, not runtime proof. -->

### Analysis coverage

**Effect analysis partially available.** Flow assembly and source effect analysis are separate; empty observations do not prove an empty handler body.

Source steps: 1130; effect analysis evaluated: 641, partial: 19, unavailable: 470. Counts include steps omitted from the displayed trace.

Collector observations for 660 source steps with known totals: observed: 3484, emitted: 3389, omitted: 95. Unavailable totals are excluded.

- Callable record unavailable for one or more source steps; those steps have no represented callable body.
- Effect collector omitted observations before flow assembly; displayed effects are partial.
- Effect collector totals unavailable; observed counts cover captured records only.

| Step | Callable record | Effect analysis | Collector totals | Observed | Emitted | Omitted |
|---|---|---|---|---:|---:|---:|
| `main (backend/app/cli/iteration_publish.py)` | `available` | `partial` | `available` | `42` | `26` | `16` |
| `build_parser().parse_args (backend/app/cli/iteration_publish.py:main)` | `not_applicable` | `not_applicable` | `not_applicable` | — | — | — |
| `build_parser (backend/app/cli/iteration_publish.py)` | `available` | `partial` | `available` | `12` | `9` | `3` |
| `argparse.ArgumentParser (backend/app/cli/iteration_publish.py:build_parser)` | `not_applicable` | `not_applicable` | `not_applicable` | — | — | — |
| `parser.add_subparsers (backend/app/cli/iteration_publish.py:build_parser)` | `not_applicable` | `not_applicable` | `not_applicable` | — | — | — |
| `add_arguments (backend/app/cli/iteration_coordinator.py)` | `available` | `evaluated` | `available` | `2` | `2` | `0` |
| `commands.add_parser (backend/app/cli/iteration…rdinator.py:add_arguments)` | `not_applicable` | `not_applicable` | `not_applicable` | — | — | — |
| `parser.add_argument (backend/app/cli/iteration…rdinator.py:add_arguments)` | `not_applicable` | `not_applicable` | `not_applicable` | — | — | — |
| `parser.add_argument (backend/app/cli/iteration…rdinator.py:add_arguments)` | `not_applicable` | `not_applicable` | `not_applicable` | — | — | — |
| `parser.add_argument (backend/app/cli/iteration…rdinator.py:add_arguments)` | `not_applicable` | `not_applicable` | `not_applicable` | — | — | — |
| `parser.add_argument (backend/app/cli/iteration…rdinator.py:add_arguments)` | `not_applicable` | `not_applicable` | `not_applicable` | — | — | — |
| `parser.add_argument (backend/app/cli/iteration…rdinator.py:add_arguments)` | `not_applicable` | `not_applicable` | `not_applicable` | — | — | — |

```mermaid
flowchart LR
    s1["1. main (backend/app/cli/iteration_publish.py)"]
    s2["2. build_parser().parse_args (backend/app/cli/iteration_publish.py:main)"]
    s3["3. build_parser (backend/app/cli/iteration_publish.py)"]
    s4["4. argparse.ArgumentParser (backend/app/cli/iteration_publish.py:build_parser)"]
    s5["5. parser.add_subparsers (backend/app/cli/iteration_publish.py:build_parser)"]
    s6["6. add_arguments (backend/app/cli/iteration_coordinator.py)"]
    s7["7. commands.add_parser (backend/app/cli/iteration…rdinator.py:add_arguments)"]
    s8["8. parser.add_argument (backend/app/cli/iteration…rdinator.py:add_arguments)"]
    s9["9. parser.add_argument (backend/app/cli/iteration…rdinator.py:add_arguments)"]
    s10["10. parser.add_argument (backend/app/cli/iteration…rdinator.py:add_arguments)"]
    s11["11. parser.add_argument (backend/app/cli/iteration…rdinator.py:add_arguments)"]
    s12["12. parser.add_argument (backend/app/cli/iteration…rdinator.py:add_arguments)"]
    s1 -. "build_parser().parse_args (backend/app/cli/iteration_publish.py:main)(argv)" .-> s2
    s1 -->|"build_parser (backend/app/cli/iteration_publish.py)(data not statically known)"| s3
    s3 -. "argparse.ArgumentParser (backend/app/cli/iteration_publish.py:build_parser)(description=__doc__)" .-> s4
    s3 -. "parser.add_subparsers (backend/app/cli/iteration_publish.py:build_parser)(dest='command', required=True)" .-> s5
    s3 -->|"add_arguments (backend/app/cli/iteration_coordinator.py)(commands)"| s6
    s6 -. "commands.add_parser (backend/app/cli/iteration…rdinator.py:add_arguments)('coordinate', help='Run an enrolled PM writer on a scoped assignment queue')" .-> s7
    s6 -. "parser.add_argument (backend/app/cli/iteration…rdinator.py:add_arguments)('--instance-profile', required=True, type=Path)" .-> s8
    s6 -. "parser.add_argument (backend/app/cli/iteration…rdinator.py:add_arguments)('--expected-generation', required=True, type=int)" .-> s9
    s6 -. "parser.add_argument (backend/app/cli/iteration…rdinator.py:add_arguments)(…)" .-> s10
    s6 -. "parser.add_argument (backend/app/cli/iteration…rdinator.py:add_arguments)('--interval', type=int, default=60)" .-> s11
    s6 -. "parser.add_argument (backend/app/cli/iteration…rdinator.py:add_arguments)('--once', action='store_true')" .-> s12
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
    click s6 "../modules/iteration_coordinator.md"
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
| `main (backend/app/cli/iteration_publish.py)` | `argv: list[str] \| None`, `doctor_http_get` | `sys`, `httpx`, `sqlite3`, `subprocess`, `sys`, `Hold`, `sys`, `httpx` | - | `coordinate(...)`, `capture(...)`, `quota_check(...)`, `dispatch(...)`, `run_hooks(...)`, `...`, `0`, `0` |
| `build_parser().parse_args (backend/app/cli/iteration_publish.py:main)` | - | - | - | - |
| `build_parser (backend/app/cli/iteration_publish.py)` | - | `Path`, `Path`, `Path`, `Path`, `Path`, `Path`, `Path`, `Path` | - | `parser` |
| `argparse.ArgumentParser (backend/app/cli/iteration_publish.py:build_parser)` | - | - | - | - |
| `parser.add_subparsers (backend/app/cli/iteration_publish.py:build_parser)` | - | - | - | - |
| `add_arguments (backend/app/cli/iteration_coordinator.py)` | `commands` | `Path` | - | - |
| `commands.add_parser (backend/app/cli/iteration…rdinator.py:add_arguments)` | - | - | - | - |
| `parser.add_argument (backend/app/cli/iteration…rdinator.py:add_arguments)` | - | - | - | - |
| `parser.add_argument (backend/app/cli/iteration…rdinator.py:add_arguments)` | - | - | - | - |
| `parser.add_argument (backend/app/cli/iteration…rdinator.py:add_arguments)` | - | - | - | - |
| `parser.add_argument (backend/app/cli/iteration…rdinator.py:add_arguments)` | - | - | - | - |
| `parser.add_argument (backend/app/cli/iteration…rdinator.py:add_arguments)` | - | - | - | - |

### Call data

| From | To | Line | Call |
|---|---|---:|---|
| main (backend/app/cli/iteration_publish.py) | build_parser().parse_args (backend/app/cli/iteration_publish.py:main) | 1051 | `build_parser().parse_args(argv)` |
| main (backend/app/cli/iteration_publish.py) | build_parser (backend/app/cli/iteration_publish.py) | 1051 | `build_parser(data not statically known)` |
| build_parser (backend/app/cli/iteration_publish.py) | argparse.ArgumentParser (backend/app/cli/iteration_publish.py:build_parser) | 983 | `argparse.ArgumentParser(description=__doc__)` |
| build_parser (backend/app/cli/iteration_publish.py) | parser.add_subparsers (backend/app/cli/iteration_publish.py:build_parser) | 984 | `parser.add_subparsers(dest='command', required=True)` |
| build_parser (backend/app/cli/iteration_publish.py) | add_arguments (backend/app/cli/iteration_coordinator.py) | 986 | `iteration_coordinator.add_arguments(commands)` |
| add_arguments (backend/app/cli/iteration_coordinator.py) | commands.add_parser (backend/app/cli/iteration…rdinator.py:add_arguments) | 2301 | `commands.add_parser('coordinate', help='Run an enrolled PM writer on a scoped assignment queue')` |
| add_arguments (backend/app/cli/iteration_coordinator.py) | parser.add_argument (backend/app/cli/iteration…rdinator.py:add_arguments) | 2302 | `parser.add_argument('--instance-profile', required=True, type=Path)` |
| add_arguments (backend/app/cli/iteration_coordinator.py) | parser.add_argument (backend/app/cli/iteration…rdinator.py:add_arguments) | 2303 | `parser.add_argument('--expected-generation', required=True, type=int)` |
| add_arguments (backend/app/cli/iteration_coordinator.py) | parser.add_argument (backend/app/cli/iteration…rdinator.py:add_arguments) | 2304 | `parser.add_argument('--handover', action='store_true', help='Explicitly replace the specified current writer')` |
| add_arguments (backend/app/cli/iteration_coordinator.py) | parser.add_argument (backend/app/cli/iteration…rdinator.py:add_arguments) | 2305 | `parser.add_argument('--interval', type=int, default=60)` |
| add_arguments (backend/app/cli/iteration_coordinator.py) | parser.add_argument (backend/app/cli/iteration…rdinator.py:add_arguments) | 2306 | `parser.add_argument('--once', action='store_true')` |

### Boundary effects

| Kind | Target | Step | Line |
|---|---|---|---:|
| output | `print` | `main` | 1085 |
| output | `print` | `main` | 1100 |
| mutation | `doctor_args.extend` | `main` | 1119 |
| mutation | `doctor_args.extend` | `main` | 1121 |
| mutation | `doctor_args.append` | `main` | 1123 |
| output | `print` | `main` | 1138 |
| output | `print` | `main` | 1141 |
| output | `print` | `main` | 1144 |

### Static analysis gaps

| Kind | Step | Target | Line |
|---|---|---|---:|
| unresolved_call | `main` | `build_parser().parse_args` | 1051 |
| external_call | `build_parser` | `argparse.ArgumentParser` | 983 |
| unresolved_call | `build_parser` | `parser.add_subparsers` | 984 |
| unresolved_call | `add_arguments` | `commands.add_parser` | 2301 |
| unresolved_call | `add_arguments` | `parser.add_argument` | 2302 |
| unresolved_call | `add_arguments` | `parser.add_argument` | 2303 |
| unresolved_call | `add_arguments` | `parser.add_argument` | 2304 |
| unresolved_call | `add_arguments` | `parser.add_argument` | 2305 |
| unresolved_call | `add_arguments` | `parser.add_argument` | 2306 |
| step_limit | `main` | `first 12 steps` | 0 |
| truncated_flow | `main` | `depth limit` | 0 |

## Behavior

The local publish command binds an authorized repository, target branch, candidate commit and CI qualification to a durable journal before the GitHub write. On restart it reconciles the recorded candidate and reuses the worker submission key. The worker records criterion evidence and links under its assignment fence. A coordinator using a separate credential can then read the current canonical task and its evidence.

`workchord-iteration doctor` delegates to the profile doctor and returns its exit status before entering the publication workflow. It forwards the checkout location, any supplied instance and host profiles, the output format, and the optional model probe setting.

When `ci-contract` receives any target option, it requires the repository, branch, and remote together. Before selecting jobs, it checks that the remote matches the repository, the checkout is clean at the supplied head, and GitHub reports the supplied base as the current tip of the target branch. A moved target puts qualification on hold.

`workchord-iteration run` creates a supervisor journal. Supervisor `resume` uses the saved journal, while legacy publication resume uses the original publication inputs. `status` reports the next owner, action, and any blocker. Live status adds read-only GitHub and WorkChord checks according to the recorded stage.

Supervisor `status` reports the highest task version available from the worker fence, submission and renewal evidence, and coordinator readback. Live status can include a newer observation without writing it to the journal.

`workchord-iteration dispatch` rechecks the server-selected assignment, queue revision and worker capacity before reserving a compatible free host slot. A shared host journal prevents competing reservations for the same physical slot across projects. The command reports each worker’s reservation or hold reason.
