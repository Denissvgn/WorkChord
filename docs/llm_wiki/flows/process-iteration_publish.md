# iteration_publish

**Entry point:** `main` (`process`)
**Source:** [iteration_publish](../modules/iteration_publish.md)
**Modules touched:** [agent_service](../modules/agent_service.md), [autonomy_canonical](../modules/autonomy_canonical.md), [ci_scope](../modules/ci_scope.md), [github_status_service](../modules/github_status_service.md), and 20 more

**Complete modules touched:**

- [agent_service](../modules/agent_service.md)
- [autonomy_canonical](../modules/autonomy_canonical.md)
- [ci_scope](../modules/ci_scope.md)
- [github_status_service](../modules/github_status_service.md)
- [iteration_advisory](../modules/iteration_advisory.md)
- [iteration_ci](../modules/iteration_ci.md)
- [iteration_ci_jobs](../modules/iteration_ci_jobs.md)
- [iteration_coordinator](../modules/iteration_coordinator.md)
- [iteration_delivery](../modules/iteration_delivery.md)
- [iteration_dispatch](../modules/iteration_dispatch.md)
- [iteration_hooks](../modules/iteration_hooks.md)
- [iteration_limits](../modules/iteration_limits.md)
- [iteration_profiles](../modules/iteration_profiles.md)
- [iteration_publish](../modules/iteration_publish.md)
- [iteration_reads](../modules/iteration_reads.md)
- [iteration_recovery](../modules/iteration_recovery.md)
- [iteration_release](../modules/iteration_release.md)
- [iteration_review](../modules/iteration_review.md)
- [iteration_supervisor](../modules/iteration_supervisor.md)
- [iteration_watch](../modules/iteration_watch.md)
- [schemas_agent](../modules/schemas_agent.md)
- [services_work_metrics](../modules/services_work_metrics.md)
- [subscription_sources](../modules/subscription_sources.md)
- [time](../modules/time.md)

**Related modules:** [agent_service](../modules/agent_service.md), [iteration_advisory](../modules/iteration_advisory.md), [iteration_ci](../modules/iteration_ci.md), [iteration_coordinator](../modules/iteration_coordinator.md), and 10 more

**Complete related modules:**

- [agent_service](../modules/agent_service.md)
- [iteration_advisory](../modules/iteration_advisory.md)
- [iteration_ci](../modules/iteration_ci.md)
- [iteration_coordinator](../modules/iteration_coordinator.md)
- [iteration_delivery](../modules/iteration_delivery.md)
- [iteration_dispatch](../modules/iteration_dispatch.md)
- [iteration_hooks](../modules/iteration_hooks.md)
- [iteration_limits](../modules/iteration_limits.md)
- [iteration_profiles](../modules/iteration_profiles.md)
- [iteration_review](../modules/iteration_review.md)
- [iteration_supervisor](../modules/iteration_supervisor.md)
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
    participant p3 as deliver
    participant p4 as capture
    participant p5 as quota_check
    participant p6 as dispatch
    participant p7 as advisory
    participant p8 as check_hook_gate
    participant p9 as run_hooks
    participant p10 as check_contract_gate
    participant p11 as collect_qualification
    participant p12 as coordinator_readback
    participant p13 as renew_verification
    participant p14 as review_status
    participant p15 as review
    participant p16 as main (backend/app/cli/iteration_profiles.py)
    participant p17 as status
    participant p18 as execute
    participant p19 as publish
    participant p20 as require_frozen_candidate
    participant p21 as project_ci_jobs
    participant p22 as aggregate_components
    participant p23 as Hold
    participant p24 as write_json_atomic
    participant p25 as load_json
    participant p26 as digest
    participant p27 as _ask_question
    participant p28 as host
    participant p29 as getattr (backend/app/cli/iteration_publish.py:main)
    participant p30 as build_parser().parse_args (backend/app/cli/iteration_publish.py:main)
    p0->>p1: build_parser (backend/app/cli/iteration_publish.py)
    p0->>p2: coordinate
    p0->>p3: deliver
    p0->>p4: capture
    p0->>p5: quota_check
    p0->>p6: dispatch
    p0->>p7: advisory
    p0->>p8: check_hook_gate
    p0->>p9: run_hooks
    p0->>p10: check_contract_gate
    p0->>p11: collect_qualification
    p0->>p12: coordinator_readback
    p0->>p13: renew_verification
    p0->>p14: review_status
    p0->>p15: review
    p0->>p16: main (backend/app/cli/iteration_profiles.py)
    p0->>p17: status
    p0->>p18: execute
    p0->>p19: publish
    p0->>p20: require_frozen_candidate
    p0->>p21: project_ci_jobs
    p0->>p22: aggregate_components
    p0->>p23: Hold
    p0->>p24: write_json_atomic
    p0->>p25: load_json
    p0->>p26: digest
    p7->>p27: _ask_question
    p2->>p28: host
    p0-->>p29: getattr (backend/app/cli/iteration_publish.py:main)(iteration_watch, args.command.replace(...))
    p0-->>p30: build_parser().parse_args (backend/app/cli/iteration_publish.py:main)(argv)
```

> Call sequence diagram shows 30 of 4094 interactions; 4064 omitted to keep the visualization within the 30-interaction and generated-diagram limits, with uncertain identities omitted rather than inferred.

> Captured boundary calls: external 1 of 963 (962 omitted); unresolved 1 of 1659 (1658 omitted). These counts cover the captured static trace.

Omitted captured detail, grouped by actual caller occurrence and target module:

| Caller | Parent step | Target module | Kind | Omitted interactions |
| --- | --- | --- | --- | --- |
| `backend/app/cli/iteration_publish.py:build_parser` | 3 | - | external | 3 |
| `backend/app/cli/iteration_publish.py:build_parser` | 3 | - | unresolved | 32 |
| `backend/app/cli/iteration_publish.py:build_parser` | 3 | [backend/app/cli/iteration_coordinator.py](../modules/iteration_coordinator.md) | internal | 1 |
| `backend/app/cli/iteration_coordinator.py:add_arguments` | 6 | - | unresolved | 7 |
| `backend/app/cli/iteration_publish.py:build_parser` | 3 | [backend/app/cli/iteration_advisory.py](../modules/iteration_advisory.md) | internal | 1 |
| `backend/app/cli/iteration_advisory.py:add_arguments` | 14 | - | unresolved | 24 |
| `backend/app/cli/iteration_advisory.py:add_arguments` | 14 | - | external | 2 |
| `backend/app/cli/iteration_publish.py:build_parser` | 3 | [backend/app/cli/iteration_dispatch.py](../modules/iteration_dispatch.md) | internal | 1 |
> Omission summary shows 8 of 879 groups; 871 further groups are not expanded here. Counts above include all omitted interactions.
> Detailed flow queries retain their own coverage and limits; omitted paths may execute at runtime.

> Trace truncated at the depth limit; deeper calls are omitted.

## Data flow

<!-- Auto-generated static analysis. Treat values and boundaries as best-effort hints, not runtime proof. -->

### Analysis coverage

**Effect analysis partially available.** Flow assembly and source effect analysis are separate; empty observations do not prove an empty handler body.

Source steps: 1473; effect analysis evaluated: 958, partial: 26, unavailable: 489. Counts include steps omitted from the displayed trace.

Collector observations for 984 source steps with known totals: observed: 5088, emitted: 4946, omitted: 142. Unavailable totals are excluded.

- Callable record unavailable for one or more source steps; those steps have no represented callable body.
- Effect collector omitted observations before flow assembly; displayed effects are partial.
- Effect collector totals unavailable; observed counts cover captured records only.

| Step | Callable record | Effect analysis | Collector totals | Observed | Emitted | Omitted |
|---|---|---|---|---:|---:|---:|
| `main (backend/app/cli/iteration_publish.py)` | `available` | `partial` | `available` | `45` | `27` | `18` |
| `build_parser().parse_args (backend/app/cli/iteration_publish.py:main)` | `not_applicable` | `not_applicable` | `not_applicable` | — | — | — |
| `build_parser (backend/app/cli/iteration_publish.py)` | `available` | `partial` | `available` | `14` | `9` | `5` |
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
| `main (backend/app/cli/iteration_publish.py)` | `argv: list[str] \| None`, `doctor_http_get` | `sys`, `httpx`, `sqlite3`, `subprocess`, `sys`, `Hold`, `sys`, `httpx` | `result[...]` | `coordinate(...)`, `deliver(...)`, `capture(...)`, `quota_check(...)`, `dispatch(...)`, `advisory(...)`, `run_hooks(...)`, `...` |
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
| main (backend/app/cli/iteration_publish.py) | build_parser().parse_args (backend/app/cli/iteration_publish.py:main) | 1111 | `build_parser().parse_args(argv)` |
| main (backend/app/cli/iteration_publish.py) | build_parser (backend/app/cli/iteration_publish.py) | 1111 | `build_parser(data not statically known)` |
| build_parser (backend/app/cli/iteration_publish.py) | argparse.ArgumentParser (backend/app/cli/iteration_publish.py:build_parser) | 1037 | `argparse.ArgumentParser(description=__doc__)` |
| build_parser (backend/app/cli/iteration_publish.py) | parser.add_subparsers (backend/app/cli/iteration_publish.py:build_parser) | 1038 | `parser.add_subparsers(dest='command', required=True)` |
| build_parser (backend/app/cli/iteration_publish.py) | add_arguments (backend/app/cli/iteration_coordinator.py) | 1040 | `iteration_coordinator.add_arguments(commands)` |
| add_arguments (backend/app/cli/iteration_coordinator.py) | commands.add_parser (backend/app/cli/iteration…rdinator.py:add_arguments) | 2380 | `commands.add_parser('coordinate', help='Run an enrolled PM writer on a scoped assignment queue')` |
| add_arguments (backend/app/cli/iteration_coordinator.py) | parser.add_argument (backend/app/cli/iteration…rdinator.py:add_arguments) | 2381 | `parser.add_argument('--instance-profile', required=True, type=Path)` |
| add_arguments (backend/app/cli/iteration_coordinator.py) | parser.add_argument (backend/app/cli/iteration…rdinator.py:add_arguments) | 2382 | `parser.add_argument('--expected-generation', required=True, type=int)` |
| add_arguments (backend/app/cli/iteration_coordinator.py) | parser.add_argument (backend/app/cli/iteration…rdinator.py:add_arguments) | 2383 | `parser.add_argument('--handover', action='store_true', help='Explicitly replace the specified current writer')` |
| add_arguments (backend/app/cli/iteration_coordinator.py) | parser.add_argument (backend/app/cli/iteration…rdinator.py:add_arguments) | 2384 | `parser.add_argument('--interval', type=int, default=60)` |
| add_arguments (backend/app/cli/iteration_coordinator.py) | parser.add_argument (backend/app/cli/iteration…rdinator.py:add_arguments) | 2385 | `parser.add_argument('--once', action='store_true')` |

### Boundary effects

| Kind | Target | Step | Line |
|---|---|---|---:|
| output | `print` | `main` | 1150 |
| output | `print` | `main` | 1163 |
| mutation | `doctor_args.extend` | `main` | 1182 |
| mutation | `doctor_args.extend` | `main` | 1184 |
| mutation | `doctor_args.append` | `main` | 1186 |
| output | `print` | `main` | 1201 |
| output | `print` | `main` | 1204 |
| output | `print` | `main` | 1207 |

### Static analysis gaps

| Kind | Step | Target | Line |
|---|---|---|---:|
| unresolved_call | `main` | `build_parser().parse_args` | 1111 |
| external_call | `build_parser` | `argparse.ArgumentParser` | 1037 |
| unresolved_call | `build_parser` | `parser.add_subparsers` | 1038 |
| unresolved_call | `add_arguments` | `commands.add_parser` | 2380 |
| unresolved_call | `add_arguments` | `parser.add_argument` | 2381 |
| unresolved_call | `add_arguments` | `parser.add_argument` | 2382 |
| unresolved_call | `add_arguments` | `parser.add_argument` | 2383 |
| unresolved_call | `add_arguments` | `parser.add_argument` | 2384 |
| unresolved_call | `add_arguments` | `parser.add_argument` | 2385 |
| step_limit | `main` | `first 12 steps` | 0 |
| truncated_flow | `main` | `depth limit` | 0 |

## Behavior

The local publish command binds an authorized repository, target branch, candidate commit and CI qualification to a durable journal before the GitHub write. On restart it reconciles the recorded candidate and reuses the worker submission key. The worker records criterion evidence and links under its assignment fence. A coordinator using a separate credential can then read the current canonical task and its evidence.

`workchord-iteration doctor` delegates to the profile doctor and returns its exit status before entering the publication workflow. It forwards the checkout location, any supplied instance and host profiles, the output format, and the optional model probe setting.

When `ci-contract` receives any target option, it requires the repository, branch, and remote together. Before selecting jobs, it checks that the remote matches the repository, the checkout is clean at the supplied head, and GitHub reports the supplied base as the current tip of the target branch. A moved target puts qualification on hold.

`workchord-iteration run` creates a supervisor journal. Supervisor `resume` uses the saved journal, while legacy publication resume uses the original publication inputs. `status` reports the next owner, action, and any blocker. Live status adds read-only GitHub and WorkChord checks according to the recorded stage.

Supervisor `status` reports the highest task version available from the worker fence, submission and renewal evidence, and coordinator readback. Live status can include a newer observation without writing it to the journal.

`workchord-iteration dispatch` rechecks the server-selected assignment, queue revision and worker capacity before reserving a compatible free host slot. A shared host journal prevents competing reservations for the same physical slot across projects. The command reports each worker’s reservation or hold reason.
